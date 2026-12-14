"""Fill and submit one application form with Playwright.

Modes:
- dry-run: fill the form, take a screenshot, never submit.
- test: submit only on local test pages (file:// or localhost).
- live: submit anywhere, only when applicant.live_submission_enabled is true.

Every stop that cannot be completed truthfully raises Blocked with a reason,
a screenshot path, and no answer values in the error details.
State is saved after each step, so a re-run never submits twice.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

from ..errors import Blocked
from ..pangram import CheckFailed, check_statement
from .answers import answer_key_for, is_demographic

CAPTCHA_SELECTORS = ["iframe[src*='recaptcha']", "iframe[src*='hcaptcha']",
                     "iframe[src*='turnstile']", ".g-recaptcha", ".h-captcha", "[data-sitekey]"]
CAPTCHA_TEXT = re.compile(r"verify (that )?you are (a )?human|i'?m not a robot", re.I)
ASSESSMENT_TEXT = re.compile(r"\b(online assessment|coding (challenge|assessment)|timed (test|assessment)|"
                             r"hackerrank|codility|codesignal)\b", re.I)
LOGIN_TEXT = re.compile(r"\b(verification code|one[- ]time (code|password)|verify your (email|identity)|"
                        r"two[- ]factor)\b", re.I)
CONFIRM_TEXT = re.compile(r"thank you for (applying|your application)|application (was |has been )?"
                          r"(received|submitted)|we('ve| have) received your application", re.I)
FINAL_ACTION = re.compile(r"^\s*(submit( (my |your )?application)?|apply( now)?|send( my)? application|"
                          r"complete (my )?application|finish and submit)\s*$", re.I)
STEP_ACTION = re.compile(r"\b(continue|next|review|save and continue|proceed)\b", re.I)
UPLOAD_BUSY = re.compile(r"\b(uploading|processing (your )?(file|resume|résumé)|scanning)\b", re.I)
UPLOAD_ERROR = re.compile(r"upload (failed|error)|(could not|couldn'?t|unable to) (upload|attach)|"
                          r"file (is )?too large|unsupported file|invalid file", re.I)
DECLINE_OPTION = re.compile(r"decline|prefer not|do not wish|don'?t wish|not to (say|answer|disclose)", re.I)


@dataclass
class ApplicationState:
    application_id: str
    url: str
    step: str = "new"                 # new, filled, submitted, confirmed, blocked
    mode: str = "dry-run"
    filled: list[dict] = field(default_factory=list)   # label and source only, never the value
    screenshots: list[str] = field(default_factory=list)
    blocked: dict | None = None
    checks: list[str] = field(default_factory=list)    # preflight and review checks that passed
    confirmation: str | None = None
    updated: str = ""

    @classmethod
    def load(cls, state_dir: Path, application_id: str, url: str) -> "ApplicationState":
        path = state_dir / f"{_safe(application_id)}.json"
        if path.exists():
            return cls(**json.loads(path.read_text()))
        return cls(application_id=application_id, url=url)

    def save(self, state_dir: Path) -> None:
        state_dir.mkdir(parents=True, exist_ok=True)
        self.updated = datetime.now().isoformat(timespec="seconds")
        (state_dir / f"{_safe(self.application_id)}.json").write_text(json.dumps(asdict(self), indent=2))


def _fnv(data: bytes) -> int:
    """FNV-1a 32-bit. The same sum runs in the page, so the two can be compared."""
    h = 0x811C9DC5
    for b in data:
        h = ((h ^ b) * 0x01000193) & 0xFFFFFFFF
    return h


FILE_SUM_JS = """async (el) => {
    const f = el.files && el.files[0];
    if (!f) return null;
    const bytes = new Uint8Array(await f.arrayBuffer());
    let h = 0x811C9DC5;
    for (const b of bytes) { h = Math.imul(h ^ b, 0x01000193) >>> 0; }
    return {name: f.name, size: f.size, sum: h};
}"""


def _safe(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]", "_", text)[:80]


def is_test_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme == "file" or parsed.hostname in ("localhost", "127.0.0.1")


def launch_browser(playwright):
    """Use PERSONAL_AI_CHROMIUM when the bundled browser does not match the installed Playwright."""
    path = os.environ.get("PERSONAL_AI_CHROMIUM")
    return playwright.chromium.launch(executable_path=path) if path else playwright.chromium.launch()


def open_profile(playwright, profile_dir: Path, headless: bool = False):
    """Open the Applicant's own persistent browser profile. Sign-ins made there stay for later runs."""
    profile_dir = Path(profile_dir)
    profile_dir.mkdir(parents=True, exist_ok=True)
    options = {"headless": headless}
    if os.environ.get("PERSONAL_AI_CHROMIUM"):
        options["executable_path"] = os.environ["PERSONAL_AI_CHROMIUM"]
    return playwright.chromium.launch_persistent_context(str(profile_dir), **options)


def _label_for(page, el) -> str:
    return el.evaluate("""(el) => {
        const byFor = el.id && document.querySelector(`label[for="${CSS.escape(el.id)}"]`);
        const wrap = el.closest('label');
        const legend = el.closest('fieldset') && el.closest('fieldset').querySelector('legend');
        let question = '';
        for (let n = el.parentElement, i = 0; n && i < 6 && !question; n = n.parentElement, i++) {
            const l = n.querySelector('legend, label');
            if (l && !l.contains(el) && !(el.id && l.htmlFor === el.id)) question = l.innerText;
        }
        // A radio's own label is an option. The question is the group's legend or title.
        if (el.type === 'radio') return ((legend && legend.innerText) || question || el.name || '').trim();
        return (byFor && byFor.innerText) || (wrap && wrap.innerText) || el.getAttribute('aria-label')
            || (legend && legend.innerText) || question || el.getAttribute('placeholder') || el.name || '';
    }""").strip()


class ApplicationRunner:
    def __init__(self, *, answers: dict[str, str], documents: dict[str, str],
                 extra_answers: dict[str, str | dict[str, str]] | None = None, mode: str = "dry-run",
                 live_enabled: bool = False, demographic_policy: str | None = None,
                 state_dir: Path = Path(".state/applications"),
                 screenshots_dir: Path = Path(".state/screenshots")):
        if mode not in ("dry-run", "test", "live"):
            raise ValueError("mode must be dry-run, test, or live")
        self.answers = answers
        self.documents = documents                  # {"resume": path, "cover_letter": path}
        self.extra = {k.strip().lower(): v for k, v in (extra_answers or {}).items()}
        self.mode = mode
        self.live_enabled = live_enabled
        self.demographic_policy = demographic_policy
        self.state_dir = Path(state_dir)
        self.screenshots_dir = Path(screenshots_dir)
        self._resume_control = None                 # the employer's résumé control this run filled

    # ------------------------------------------------------------------ public

    def run(self, page, application_id: str, url: str) -> ApplicationState:
        state = ApplicationState.load(self.state_dir, application_id, url)
        state.mode = self.mode
        if state.step in ("submitted", "confirmed"):
            # Never submit twice. A submitted-but-unconfirmed run needs a human check.
            if state.step == "submitted":
                self._block(page, state, "error", "an earlier run submitted without a confirmation; "
                            "check the employer site before retrying", screenshot=False)
            return state
        if self.mode == "live" and not self.live_enabled:
            self._block(page, state, "live_submission_disabled",
                        "live submission is turned off in config", screenshot=False)
        state.blocked = None
        state.filled = []
        state.checks = []
        self._resume_control = None
        self._preflight(page, state)
        page.goto(url)
        try:
            page.wait_for_load_state("networkidle", timeout=20000)
        except Exception:
            pass                                    # a page that never goes idle is checked as it is
        self._wait_for_verification(page, state)
        self._fill(page, state)
        state.step = "filled"
        state.screenshots.append(self._screenshot(page, application_id, "filled"))
        state.save(self.state_dir)
        if self.mode == "dry-run" or (self.mode == "test" and not is_test_url(url)):
            return state
        self._verify_resume(page, state)
        if self.mode == "live":
            self._check_final_statements(page, state)
        self._submit(page, state)
        return state

    # ----------------------------------------------------------------- helpers

    def _screenshot(self, page, application_id: str, tag: str) -> str:
        self.screenshots_dir.mkdir(parents=True, exist_ok=True)
        path = self.screenshots_dir / f"{_safe(application_id)}-{tag}.png"
        page.screenshot(path=str(path), full_page=True)
        return str(path)

    def _block(self, page, state: ApplicationState, reason: str, message: str,
               screenshot: bool = True, **details) -> None:
        shot = self._screenshot(page, state.application_id, f"blocked-{reason}") if screenshot else None
        if shot:
            state.screenshots.append(shot)
        if state.step not in ("submitted", "confirmed"):
            state.step = "blocked"
        state.blocked = {"reason": reason, "message": message, "screenshot": shot, **details}
        state.save(self.state_dir)
        raise Blocked(reason, message, screenshot=shot, **details)

<<<<<<< HEAD
    def _preflight(self, page, state: ApplicationState) -> None:
        """Before filling anything, prove this runner can read the résumé and upload it."""
        path = self.documents.get("resume")
        if not path or not Path(path).exists():
            self._block(page, state, "missing_fact", "the résumé is not available to this runner",
                        screenshot=False, field="resume")
        try:
            readable = Path(path).read_bytes()[:5] == b"%PDF-"
        except OSError:
            readable = False
        if not readable:
            self._block(page, state, "preflight_failed", "this runner cannot read the résumé as a PDF",
                        screenshot=False, field="resume")
        page.set_content("<input type=file id=probe>")
        try:
            page.set_input_files("#probe", path)
            uploaded = page.eval_on_selector("#probe", "el => el.files.length && el.files[0].size > 0 "
                                             "? el.files[0].name : ''")
        except Exception:
            uploaded = ""
        if uploaded != Path(path).name:
            self._block(page, state, "preflight_failed", "this runner cannot upload files",
                        screenshot=False, field="resume")
        state.checks.append("preflight: résumé readable and uploadable")
        state.save(self.state_dir)

    def _verify_resume(self, page, state: ApplicationState) -> None:
        """This run must have put the intended PDF on the employer's résumé control, and the upload must
        have finished. A résumé already attached under the same file name does not count."""
        control = self._resume_control
        if control is None:
            if re.search(r"resume|résumé|\bcv\b", page.inner_text("body"), re.I):
                self._block(page, state, "resume_not_verified",
                            "this run did not select a résumé on the employer's résumé control", field="resume")
            return                                  # this form takes no résumé
        local = Path(self.documents["resume"]).read_bytes()
        held = control.evaluate(FILE_SUM_JS)
        if not held or held["name"] != Path(self.documents["resume"]).name \
                or held["size"] != len(local) or held["sum"] != _fnv(local):
            self._block(page, state, "resume_not_verified",
                        "the employer's résumé control does not hold the PDF this run selected", field="resume")
        for _ in range(30):                         # wait up to 15 s for an upload to finish
            if not UPLOAD_BUSY.search(page.inner_text("body")):
                break
            page.wait_for_timeout(500)
        else:
            self._block(page, state, "resume_not_verified", "the résumé upload did not finish", field="resume")
        if UPLOAD_ERROR.search(page.inner_text("body")):
            self._block(page, state, "resume_not_verified", "the employer reported a résumé upload error",
                        field="resume")
        state.checks.append(f"review: résumé {held['name']} selected and uploaded")
        state.save(self.state_dir)
=======
    def _wait_for_verification(self, page, state):
        import sys

        while True:
            try:
                self._check_blockers(page, state)
                state.blocked = None
                state.step = "new"
                state.save(self.state_dir)
                return
            except Blocked as exc:
                if exc.reason not in ("captcha", "login_verification"):
                    raise
                if not getattr(self, "interactive", False):
                    raise
                if not sys.stdin.isatty():
                    raise

                print("\a", end="", flush=True)
                print("\nHuman verification required.")
                print(exc.message)
                print("If no challenge is visible, the site may")
                print("use invisible CAPTCHA infrastructure.")
                print("In that case, finish the form manually")
                print("or press q to cancel.")
                print("The browser will remain open.")
                print("Complete verification manually in the browser.")
                try:
                    choice = input(
                        "Press Enter to recheck, or q to cancel: "
                    )
                except (EOFError, KeyboardInterrupt):
                    raise exc

                if choice.strip().lower() == "q":
                    raise
>>>>>>> applicant-improvements

    def _check_blockers(self, page, state: ApplicationState) -> None:
        text = page.inner_text("body")
        if any(page.query_selector(s) for s in CAPTCHA_SELECTORS) or CAPTCHA_TEXT.search(text):
            self._block(page, state, "captcha", "the page has a CAPTCHA")
        if ASSESSMENT_TEXT.search(text):
            self._block(page, state, "assessment", "the application requires an assessment")
        if LOGIN_TEXT.search(text) or page.query_selector("input[type=password]"):
            self._block(page, state, "login_verification", "the page asks for login or verification")

    def _fields(self, page):
        scope = "form " if page.query_selector("form") else ""
        return page.query_selector_all(
            f"{scope}input:not([type=hidden]):not([type=submit]):not([type=button]), {scope}select, "
            f"{scope}textarea")

    def _fill(self, page, state: ApplicationState) -> None:
        handled_radio_groups: set[str] = set()
        fields = self._fields(page)
        if not fields:
            self._block(page, state, "unsupported_step", "no application fields were found on the page")
        for el in fields:
            kind = (el.get_attribute("type") or el.evaluate("e => e.tagName")).lower()
            label = _label_for(page, el)
            required = el.get_attribute("required") is not None or el.get_attribute("aria-required") == "true"
            if kind == "radio":
                group = el.get_attribute("name") or label
                if group in handled_radio_groups:
                    continue
                handled_radio_groups.add(group)
            if kind == "file":
                self._fill_file(page, state, el, label, required)
            elif is_demographic(label):
                self._fill_demographic(page, state, el, kind, label, required)
            else:
                self._fill_answer(page, state, el, kind, label, required)

    def _fill_file(self, page, state, el, label, required) -> None:
        lower = label.lower()
        doc = "cover_letter" if "cover" in lower else "resume" if re.search(r"resume|résumé|cv\b", lower) else None
        path = self.documents.get(doc) if doc else None
        if path and Path(path).exists():
            el.set_input_files(path)
            if doc == "resume":
                self._resume_control = el
            state.filled.append({"label": label, "source": f"document:{doc}"})
        elif required:
            self._block(page, state, "missing_fact", "a required document is not available", field=label)

    def _fill_demographic(self, page, state, el, kind, label, required) -> None:
        policy = self.demographic_policy
        if policy is None:
            self._block(page, state, "demographics_not_configured",
                        "set applicant.demographic_questions before autonomous submission", field=label)
        key = label.strip().lower()
        if policy == "use_context_file" and key in self.extra:
            self._set_value(page, state, el, kind, label, self.extra[key], "context")
            return
        if self._choose_option(el, kind, DECLINE_OPTION):
            state.filled.append({"label": label, "source": "policy:decline"})
        elif required:
            self._block(page, state, "missing_fact", "no truthful default for a required voluntary question",
                        field=label)

    def _fill_answer(self, page, state, el, kind, label, required) -> None:
        extra = self.extra.get(label.strip().lower())
        key = answer_key_for(label)
        value = extra if extra is not None else self.answers.get(label.strip().lower()) or self.answers.get(key)
        statement = isinstance(value, dict)
        if statement:
            value = value.get("statement")
            if not isinstance(value, str) or not value.strip() or kind not in ("textarea", "text", "input"):
                self._block(page, state, "invalid_statement", "invalid application statement", field=label)
        if value is None and key == "full name":
            first, last = self.answers.get("first name"), self.answers.get("last name")
            value = f"{first} {last}" if first and last else None
        if value is None:
            if required:
                self._block(page, state, "missing_fact", "a required question has no truthful answer",
                            field=label)
            return
        self._set_value(page, state, el, kind, label, value, "question" if extra is not None else f"answer:{key}")

    def _statement_snapshot(self, page, state):
        statements = []
        for el in self._fields(page):
            kind = (el.get_attribute("type") or el.evaluate("e => e.tagName")).lower()
            if kind not in ("text", "input", "textarea", "search"):
                continue
            value = el.input_value()
            if not value.strip():
                continue
            label = _label_for(page, el)
            key = label.strip().lower()
            answer = self.extra.get(key)
            if is_demographic(label):
                continue
            fact = self.answers.get(key) or self.answers.get(answer_key_for(label))
            if not fact and answer_key_for(label) == "full name":
                fact = " ".join(self.answers.get(part, "") for part in ("first name", "last name")).strip()
            if not isinstance(answer, dict) and value == fact:
                continue
            expected = answer.get("statement") if isinstance(answer, dict) else answer
            if expected != value:
                self._block(page, state, "unverified_text",
                            "unexpected text in the final form; verify the field before retrying", field=label)
            # A bare string in a custom text field is subject to the same gate as a marked statement.
            statements.append((label, value))
        return statements

    def _check_final_statements(self, page, state):
        statements = self._statement_snapshot(page, state)
        for label, text in statements:
            try:
                score = check_statement(text)
            except CheckFailed as exc:
                self._block(page, state, "writing_check", str(exc), field=label)
            for entry in state.filled:
                if entry["label"] == label:
                    entry["pangram_fraction_human"] = score
        if statements != self._statement_snapshot(page, state):
            self._block(page, state, "unverified_text", "the form text changed during the writing check")

    def _set_value(self, page, state, el, kind, label, value, source) -> None:
        if kind == "select":
            options = el.evaluate("e => Array.from(e.options).map(o => o.label)")
            match = next((o for o in options if o.strip().lower() == value.strip().lower()), None)
            if match is None:
                self._block(page, state, "missing_fact", "no option matches the saved answer", field=label)
            el.select_option(label=match)
        elif kind == "checkbox" and self._click_choice_button(el, value):
            pass
        elif kind in ("radio", "checkbox"):
            if not self._choose_option(el, kind, re.compile(rf"^\s*{re.escape(value)}\s*$", re.I)):
                self._block(page, state, "missing_fact", "no option matches the saved answer", field=label)
        else:
            el.fill(value)
        state.filled.append({"label": label, "source": source})

    def _click_choice_button(self, el, value: str) -> bool:
        """Click the Yes or No button that some forms draw in place of a visible checkbox."""
        button = el.evaluate_handle(
            """(e, v) => Array.from(e.parentElement.querySelectorAll('button'))
                .find(b => b.innerText.trim().toLowerCase() === v.trim().toLowerCase()) || null""", value)
        button = button.as_element()
        if not button:
            return False
        button.click()
        return True

    def _choose_option(self, el, kind, pattern: re.Pattern) -> bool:
        if kind == "select":
            for option in el.evaluate("e => Array.from(e.options).map(o => o.label)"):
                if pattern.search(option):
                    el.select_option(label=option)
                    return True
            return False
        name = el.get_attribute("name")
        group = el.evaluate_handle(
            "(e, n) => Array.from((e.form || document).querySelectorAll(`input[name=\"${n}\"]`))", name)
        for item in group.get_properties().values():
            radio = item.as_element()
            option_label = radio.evaluate(
                "e => (e.labels && e.labels[0] && e.labels[0].innerText) || e.value || ''")
            if pattern.search(option_label):
                radio.check()
                return True
        return False

    def _action_text(self, el) -> str:
        return el.evaluate("el => (el.innerText || el.value || el.getAttribute('aria-label') || '').trim()")

    def _submit(self, page, state: ApplicationState) -> None:
        """Click only an action that is plainly the final submission. Never click Continue, Next, or Review."""
        scope = "form " if page.query_selector("form") else ""
        candidates = page.query_selector_all(f"{scope}button, {scope}input[type=submit], {scope}[role=button]")
        actions = [(el, self._action_text(el)) for el in candidates if el.is_visible()]
        final = [el for el, text in actions if FINAL_ACTION.match(text) and not STEP_ACTION.search(text)]
        if not final:
            step = next((text for _, text in actions if STEP_ACTION.search(text)), None)
            message = (f"the next action is '{step}', and multi-step forms are not supported" if step
                       else "no final submit button was found")
            self._block(page, state, "unsupported_step", message)
        if len(final) > 1:
            self._block(page, state, "unsupported_step", "more than one final submit button was found")
        button = final[0]
        state.step = "submitted"
        state.save(self.state_dir)
        button.click()
        page.wait_for_load_state()
        text = page.inner_text("body")
        found = CONFIRM_TEXT.search(text)
        state.screenshots.append(self._screenshot(page, state.application_id, "submitted"))
        if not found:
            self._block(page, state, "error", "the form was sent, but no confirmation appeared",
                        screenshot=False)
        state.step = "confirmed"
        state.confirmation = found.group(0)
        state.save(self.state_dir)

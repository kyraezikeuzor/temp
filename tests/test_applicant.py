"""Phase 4: Applicant fills truthfully, blocks with a reason, and never submits twice.

These tests use local HTML pages, so nothing leaves the machine.
"""

import json
from pathlib import Path

import pytest

from tools.browser.answers import answer_key_for, parse_answers
from tools.browser.record import record_result
from tools.errors import Blocked

playwright = pytest.importorskip("playwright.sync_api")
FORMS = Path(__file__).parent / "fixtures" / "forms"
ANSWERS = {"first name": "Test", "last name": "Person", "email": "test@example.com", "graduation year": "2027"}
WHY = {"why are you interested in this lab?": "A truthful answer written from context files."}


@pytest.fixture(scope="module")
def browser():
    from tools.browser.applicant import launch_browser
    with playwright.sync_playwright() as p:
        try:
            b = launch_browser(p)
        except Exception as exc:  # no browser in this environment
            pytest.skip(f"Chromium is not available: {exc}")
        yield b
        b.close()


@pytest.fixture
def page(browser):
    page = browser.new_page()
    yield page
    page.close()


@pytest.fixture
def resume(tmp_path):
    path = tmp_path / "resume.pdf"
    path.write_bytes(b"%PDF-1.4 test")
    return str(path)


def runner(tmp_path, resume, **kw):
    from tools.browser.applicant import ApplicationRunner
    options = dict(answers=ANSWERS, documents={"resume": resume}, extra_answers=WHY, mode="test",
                   state_dir=tmp_path / "state", screenshots_dir=tmp_path / "shots")
    options.update(kw)
    return ApplicationRunner(**options)


def url(name):
    return (FORMS / name).as_uri()


def test_label_matching_prefers_longest_phrase():
    assert answer_key_for("First name *") == "first name"
    assert answer_key_for("Full name") == "full name"
    assert answer_key_for("Are you legally authorized to work in the US?") == "work authorization"


def test_parse_answers_treats_todo_as_missing(tmp_path):
    f = tmp_path / "a.md"
    f.write_text("- Email: me@example.com\n- Phone: TODO\n- School:\n")
    assert parse_answers(f) == {"email": "me@example.com"}


def test_submits_on_test_page_and_confirms(tmp_path, resume, page):
    state = runner(tmp_path, resume).run(page, "app-1", url("simple.html"))
    assert state.step == "confirmed"
    assert "Thank you for applying" in state.confirmation
    assert all(Path(s).exists() for s in state.screenshots)
    sources = {f["label"]: f["source"] for f in state.filled}
    assert sources["Resume / CV"] == "document:resume"
    assert "How did you hear about us?" not in sources      # optional and unknown: left blank


def test_state_file_never_holds_answer_values(tmp_path, resume, page):
    runner(tmp_path, resume).run(page, "app-1", url("simple.html"))
    saved = (tmp_path / "state" / "app-1.json").read_text()
    assert "test@example.com" not in saved and "truthful answer" not in saved


def test_rerun_never_submits_twice(tmp_path, resume, page):
    r = runner(tmp_path, resume)
    r.run(page, "app-1", url("simple.html"))
    page.goto("about:blank")
    state = r.run(page, "app-1", url("simple.html"))
    assert state.step == "confirmed"
    assert page.url == "about:blank"


def test_dry_run_fills_but_does_not_submit(tmp_path, resume, page):
    state = runner(tmp_path, resume, mode="dry-run").run(page, "app-2", url("simple.html"))
    assert state.step == "filled"
    assert page.url.endswith("simple.html")


def test_test_mode_never_submits_to_a_real_site(tmp_path, resume, page, monkeypatch):
    import tools.browser.applicant as applicant
    monkeypatch.setattr(applicant, "is_test_url", lambda u: False)
    state = runner(tmp_path, resume).run(page, "app-3", url("simple.html"))
    assert state.step == "filled"


@pytest.mark.parametrize("form,reason", [("captcha.html", "captcha"), ("assessment.html", "assessment"),
                                         ("login.html", "login_verification")])
def test_blocking_pages(tmp_path, resume, page, form, reason):
    with pytest.raises(Blocked) as err:
        runner(tmp_path, resume).run(page, f"app-{reason}", url(form))
    assert err.value.reason == reason
    assert Path(err.value.details["screenshot"]).exists()


def test_missing_required_fact_blocks_with_field(tmp_path, resume, page):
    with pytest.raises(Blocked) as err:
        runner(tmp_path, resume, extra_answers={}).run(page, "app-4", url("simple.html"))
    assert err.value.reason == "missing_fact"
    assert err.value.details["field"] == "Why are you interested in this lab?"


def test_missing_required_document_blocks(tmp_path, resume, page):
    with pytest.raises(Blocked) as err:
        runner(tmp_path, resume, documents={}).run(page, "app-5", url("simple.html"))
    assert err.value.reason == "missing_fact"


def test_demographics_block_until_configured(tmp_path, resume, page):
    with pytest.raises(Blocked) as err:
        runner(tmp_path, resume).run(page, "app-6", url("demographic.html"))
    assert err.value.reason == "demographics_not_configured"


def test_decline_policy_picks_decline_options(tmp_path, resume, page):
    state = runner(tmp_path, resume, demographic_policy="decline_to_answer").run(
        page, "app-7", url("demographic.html"))
    assert state.step == "confirmed"
    assert [f["source"] for f in state.filled if f["source"].startswith("policy")] == ["policy:decline"] * 2


def test_live_mode_is_blocked_when_disabled(tmp_path, resume, page):
    with pytest.raises(Blocked) as err:
        runner(tmp_path, resume, mode="live", live_enabled=False).run(page, "app-8", url("simple.html"))
    assert err.value.reason == "live_submission_disabled"


def test_results_are_recorded_in_history(tmp_path, resume, page, table, seed):
    seed("applications", {"role": "Research Intern", "group": "Lab", "decision": "Apply", "status": "Inbox"})
    apps = table("applications")
    record = apps.all()[0]
    state = runner(tmp_path, resume).run(page, record.id, url("simple.html"))
    assert record_result(apps, record, state, {"resume": resume}) == "Submitted"
    saved = apps.all(refresh=True)[0]
    assert (saved.get("stage"), saved.get("status")) == ("Submitted", "Active")
    assert saved.get("applied")
    assert "Confirmation" in saved.get("history") and "resume.pdf" in saved.get("history")


def test_blocked_result_is_recorded(tmp_path, resume, page, table, seed):
    seed("applications", {"role": "Intern", "group": "Lab", "decision": "Apply"})
    apps = table("applications")
    record = apps.all()[0]
    r = runner(tmp_path, resume)
    with pytest.raises(Blocked):
        r.run(page, record.id, url("captcha.html"))
    from tools.browser.applicant import ApplicationState
    state = ApplicationState.load(r.state_dir, record.id, url("captcha.html"))
    assert record_result(apps, record, state, {"resume": resume}) == "Blocked"
    saved = apps.all(refresh=True)[0]
    assert saved.get("stage") == "Blocked" and "captcha" in saved.get("history")


def test_scripted_form_without_form_element(tmp_path, resume, page):
    extra = {"are you able to work on site five days per week?": "Yes",
             "which team interests you most?": "Research", "name": "Test Person"}
    state = runner(tmp_path, resume, extra_answers=extra).run(page, "app-scripted", url("scripted.html"))
    assert state.step == "confirmed"
    sources = {f["label"]: f["source"] for f in state.filled}
    assert sources["Resume"] == "document:resume"
    assert sources["Are you able to work on site five days per week?"] == "question"
    assert sources["Which team interests you most?"] == "question"


def test_page_without_fields_blocks(tmp_path, resume, page):
    with pytest.raises(Blocked) as err:
        runner(tmp_path, resume, mode="dry-run").run(page, "app-empty", url("empty.html"))
    assert err.value.reason == "unsupported_step"


@pytest.mark.parametrize("kind", ["textarea", "text"])
@pytest.mark.parametrize("wrapped", [True, False])
def test_final_writing_gate_covers_plain_and_structured_answers(tmp_path, monkeypatch, kind, wrapped):
    from unittest.mock import Mock
    from tools.browser import applicant

    label, text = "Tell us about a project", "My final wording."
    value = {"statement": text} if wrapped else text
    r = runner(tmp_path, "", mode="live", extra_answers={label: value})
    state = applicant.ApplicationState("gate", "about:blank", filled=[{"label": label}])
    element = Mock()
    element.get_attribute.return_value = kind
    element.input_value.return_value = text
    monkeypatch.setattr(r, "_fields", lambda page: [element])
    monkeypatch.setattr(applicant, "_label_for", lambda page, el: label)
    check = Mock(return_value=.95)
    monkeypatch.setattr(applicant, "check_statement", check)
    r._check_final_statements(Mock(), state)
    check.assert_called_once_with(text)
    assert state.filled[0]["pangram_fraction_human"] == .95
    check.side_effect = applicant.CheckFailed("below threshold")
    with pytest.raises(Blocked) as err:
        r._check_final_statements(Mock(), state)
    assert err.value.reason == "writing_check"


def test_final_gate_keeps_known_contact_facts_private(tmp_path, monkeypatch):
    from unittest.mock import Mock
    from tools.browser import applicant

    r = runner(tmp_path, "", mode="live")
    element = Mock()
    element.get_attribute.return_value = "text"
    element.input_value.return_value = ANSWERS["email"]
    monkeypatch.setattr(r, "_fields", lambda page: [element])
    monkeypatch.setattr(applicant, "_label_for", lambda page, el: "Email")
    check = Mock()
    monkeypatch.setattr(applicant, "check_statement", check)
    r._check_final_statements(Mock(), applicant.ApplicationState("gate", "about:blank"))
    check.assert_not_called()


def test_preflight_and_review_checks_pass_before_submit(tmp_path, resume, page):
    state = runner(tmp_path, resume).run(page, "app-pre", url("simple.html"))
    assert state.step == "confirmed"
    assert state.checks == ["preflight: résumé readable and uploadable", "review: résumé resume.pdf selected and uploaded"]


def test_unreadable_resume_blocks_before_filling(tmp_path, page):
    bad = tmp_path / "resume.pdf"
    bad.write_text("not a pdf")
    with pytest.raises(Blocked) as err:
        runner(tmp_path, str(bad)).run(page, "app-bad", url("simple.html"))
    assert err.value.reason == "preflight_failed"
    assert page.url == "about:blank"                          # the employer page was never opened


def test_review_page_without_the_resume_blocks(tmp_path, resume, page, monkeypatch):
    from tools.browser.applicant import ApplicationRunner
    monkeypatch.setattr(ApplicationRunner, "_fill_file", lambda *a, **k: None)
    with pytest.raises(Blocked) as err:
        runner(tmp_path, resume).run(page, "app-review", url("simple.html"))
    assert err.value.reason == "resume_not_verified"


def test_profile_persists_between_runs(tmp_path):
    import threading
    from tools.browser.applicant import open_profile
    profile, result = tmp_path / "profile", {}

    def run():                                      # own thread: the module already holds a Playwright session
        try:
            with playwright.sync_playwright() as p:
                context = open_profile(p, profile, headless=True)
                context.add_cookies([{"name": "signed_in", "value": "1", "url": "https://example.com",
                                      "expires": 4102444800}])
                context.close()
                context = open_profile(p, profile, headless=True)
                result["names"] = [c["name"] for c in context.cookies("https://example.com")]
                context.close()
        except Exception as exc:
            result["error"] = exc

    thread = threading.Thread(target=run)
    thread.start()
    thread.join()
    if "error" in result:
        pytest.skip(f"Chromium is not available: {result['error']}")
    assert "signed_in" in result["names"]


@pytest.fixture
def real_pdf(tmp_path):
    path = tmp_path / "resume.pdf"
    path.write_bytes(b"%PDF-1.4 the corrected resume")
    return str(path)


def test_previously_attached_resume_does_not_count(tmp_path, real_pdf, page):
    with pytest.raises(Blocked) as err:
        runner(tmp_path, real_pdf).run(page, "app-prior", url("prior-resume.html"))
    assert err.value.reason == "resume_not_verified"
    assert not page.evaluate("window.sent === true")


def test_same_name_but_different_file_does_not_count(tmp_path, real_pdf, page):
    with pytest.raises(Blocked) as err:
        runner(tmp_path, real_pdf).run(page, "app-swap", url("swapped-resume.html"))
    assert err.value.reason == "resume_not_verified"


def test_failed_upload_blocks(tmp_path, real_pdf, page):
    with pytest.raises(Blocked) as err:
        runner(tmp_path, real_pdf).run(page, "app-upload", url("upload-error.html"))
    assert err.value.reason == "resume_not_verified"


def test_continue_button_blocks_before_clicking(tmp_path, real_pdf, page):
    from tools.browser.applicant import ApplicationState
    r = runner(tmp_path, real_pdf)
    with pytest.raises(Blocked) as err:
        r.run(page, "app-multi", url("multi-step.html"))
    assert err.value.reason == "unsupported_step"
    assert "Continue" in str(err.value)
    assert not page.evaluate("window.sent === true")                 # never clicked
    assert ApplicationState.load(r.state_dir, "app-multi", "").step == "blocked"   # no attempt recorded

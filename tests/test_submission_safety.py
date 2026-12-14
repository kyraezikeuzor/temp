import pytest

from tools.browser.applicant import (
    ApplicationRunner,
    ApplicationState,
)
from tools.errors import Blocked


def test_unconfirmed_submission_cannot_retry(tmp_path):
    runner = ApplicationRunner(
        answers={},
        documents={},
        state_dir=tmp_path,
    )

    state = ApplicationState(
        application_id="test-job",
        url="https://example.com/apply",
        step="submitted",
    )
    state.save(tmp_path)

    for _ in range(3):
        with pytest.raises(Blocked):
            runner.run(None, state.application_id, state.url)

        saved = ApplicationState.load(
            tmp_path, state.application_id, state.url
        )
        assert saved.step == "submitted"


def test_confirmed_application_cannot_retry(tmp_path):
    runner = ApplicationRunner(
        answers={},
        documents={},
        state_dir=tmp_path,
    )

    state = ApplicationState(
        application_id="test-job",
        url="https://example.com/apply",
        step="confirmed",
    )
    state.save(tmp_path)

    result = runner.run(None, state.application_id, state.url)
    assert result.step == "confirmed"

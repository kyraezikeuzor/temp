from unittest.mock import Mock

import pytest

from tools import pangram


@pytest.mark.parametrize("fraction,passes", [(0.95, True), (1, True), (0.9499, False),
                                             (True, False), (None, False), (100, False)])
def test_statement_threshold(monkeypatch, fraction, passes):
    monkeypatch.setenv("PANGRAM_API_KEY", "test-value")
    replies = [{"task_id": "sample"}, {"stage": "STAGE_SUCCESS", "fraction_human": fraction}]
    request = Mock(side_effect=[Mock(status_code=200, json=Mock(return_value=r)) for r in replies])
    monkeypatch.setattr(pangram.requests, "request", request)
    if passes:
        assert pangram.check_statement("final answer") == fraction
    else:
        with pytest.raises(pangram.CheckFailed):
            pangram.check_statement("final answer")
    assert request.call_args_list[0].kwargs["json"]["text"] == "final answer"
    assert request.call_count == 2

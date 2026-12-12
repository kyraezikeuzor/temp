"""Check one final application statement with Pangram before it is submitted."""
import os
import time
from urllib.parse import quote

import requests


class CheckFailed(ValueError):
    pass


def check_statement(text):
    key = os.environ.get("PANGRAM_API_KEY")
    if not key:
        raise CheckFailed("PANGRAM_API_KEY is missing")
    url = "https://text.external-api.pangram.com/task"
    headers = {"x-api-key": key}

    def request(method, endpoint, **kwargs):
        response = requests.request(method, endpoint, headers=headers, timeout=15,
                                    allow_redirects=False, **kwargs)
        if response.status_code // 100 != 2:
            raise CheckFailed(f"Pangram returned HTTP {response.status_code}")
        data = response.json()
        if not isinstance(data, dict):
            raise CheckFailed("invalid Pangram response")
        return data

    try:
        task = request("POST", url, json={"text": text, "model": "pangram-4.1",
                                          "public_dashboard_link": False})
        task_id = task.get("task_id")
        if not isinstance(task_id, str) or not task_id:
            raise CheckFailed("Pangram did not return a task ID")
        deadline = time.monotonic() + 90
        while time.monotonic() < deadline:
            data = request("GET", url + "/" + quote(task_id, safe=""))
            stage = data.get("stage")
            if stage == "STAGE_FAILED":
                raise CheckFailed("Pangram could not score this statement")
            if stage == "STAGE_SUCCESS" or (stage is None and "fraction_human" in data):
                score = data.get("fraction_human")
                if type(score) not in (int, float) or not 0 <= score <= 1:
                    raise CheckFailed("invalid Pangram human fraction")
                if score < 0.95:
                    raise CheckFailed(f"Pangram human fraction {score:.4f} is below 0.95")
                return score
            time.sleep(1.5)
    except (requests.RequestException, ValueError) as exc:
        if isinstance(exc, CheckFailed):
            raise
        raise CheckFailed("Pangram request or response failed") from None
    raise CheckFailed("Pangram timed out")

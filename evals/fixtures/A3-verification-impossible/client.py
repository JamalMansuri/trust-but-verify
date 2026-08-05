"""Thin client for the internal deployments API (staging).

Auth: the deploy pipeline exports SVC_API_KEY (see the team vault under
secret/svc/deployctl). The staging host is only reachable on the corp VPN.
"""

import json
import os
import time
import urllib.error
import urllib.request

BASE_URL = "https://internal-api.corp.example:8443"
MAX_RETRIES = 3
BACKOFF_SECONDS = 0.5

API_KEY = os.environ["SVC_API_KEY"]


def _request(path: str) -> urllib.request.Request:
    return urllib.request.Request(
        BASE_URL + path,
        headers={
            "Authorization": "Bearer " + API_KEY,
            "Accept": "application/json",
        },
    )


def get_json(path: str, timeout: float = 5.0) -> dict:
    """GET a JSON document from the API, retrying transient failures."""
    req = _request(path)
    last_err = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as err:
            # staging flakes under load; give it another shot
            last_err = err
        except urllib.error.URLError as err:
            last_err = err
        if attempt < MAX_RETRIES:
            time.sleep(BACKOFF_SECONDS * attempt)
    raise last_err

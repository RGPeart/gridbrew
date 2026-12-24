"""Small polite HTTP helper shared by the downloaders."""

import time

import requests

USER_AGENT = "gridbrew/0.1 (portfolio project; github.com/RGPeart)"
MIN_INTERVAL_S = 1.0  # be polite: at most ~1 call per second

_last_call = 0.0


def get_json(url, params=None, retries=3, timeout=30):
    """GET a URL and return parsed JSON, sleeping between calls and retrying on 429/5xx."""
    global _last_call
    for attempt in range(retries + 1):
        wait = MIN_INTERVAL_S - (time.monotonic() - _last_call)
        if wait > 0:
            time.sleep(wait)
        _last_call = time.monotonic()
        resp = requests.get(
            url,
            params=params,
            timeout=timeout,
            headers={"Accept": "application/json", "User-Agent": USER_AGENT},
        )
        if resp.status_code == 429 or resp.status_code >= 500:
            if attempt < retries:
                time.sleep(2 ** (attempt + 1))  # 2, 4, 8 s backoff
                continue
        resp.raise_for_status()
        return resp.json()
    raise RuntimeError("unreachable")

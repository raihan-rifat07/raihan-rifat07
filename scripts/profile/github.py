"""GitHub REST client (stdlib only) + homepage live-check."""

import json
import os
import urllib.error
import urllib.request

from .config import LIVE_TIMEOUT

API_BASE = "https://api.github.com"
USER_AGENT = "raihan-rifat07-profile-updater"


def _headers():
    headers = {"Accept": "application/vnd.github+json", "User-Agent": USER_AGENT}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    return headers


def gh_get(path):
    """GET a GitHub REST endpoint, return parsed JSON."""
    req = urllib.request.Request(API_BASE + path, headers=_headers())
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def fetch_user(username):
    return gh_get(f"/users/{username}")


def fetch_repos(username):
    return gh_get(
        f"/users/{username}/repos?per_page=100&type=public&sort=updated"
    )


def check_live(url):
    """True if the homepage answers with a 2xx/3xx status.

    HEAD first; some hosts reject HEAD (405/501) — fall back to GET.
    Any network error, timeout or 4xx/5xx means not live right now.
    """
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(
                url, method=method, headers={"User-Agent": USER_AGENT}
            )
            with urllib.request.urlopen(req, timeout=LIVE_TIMEOUT) as resp:
                return resp.status < 400
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (405, 501):
                continue
            return e.code < 400
        except Exception:
            return False
    return False

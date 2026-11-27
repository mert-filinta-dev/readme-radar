"""Minimal GitHub REST API client. Stdlib only — no `requests` dependency.

Uses the public, unauthenticated API by default (60 requests/hour per IP).
Set the GITHUB_TOKEN env var to raise that limit; it's sent as a Bearer token
if present.
"""

from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.request

API_ROOT = "https://api.github.com"


class GithubError(RuntimeError):
    pass


def _get(url: str) -> dict | list:
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "readme-radar"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 403:
            raise GithubError(
                "GitHub API rate limit hit (60 req/hour unauthenticated). "
                "Set GITHUB_TOKEN to raise the limit."
            ) from exc
        if exc.code == 404:
            raise GithubError(f"Not found: {url}") from exc
        raise GithubError(f"GitHub API error {exc.code} for {url}") from exc
    except urllib.error.URLError as exc:
        raise GithubError(f"Network error reaching GitHub: {exc}") from exc


def get_repo(owner: str, name: str) -> dict:
    return _get(f"{API_ROOT}/repos/{owner}/{name}")  # type: ignore[return-value]


def get_readme_text(owner: str, name: str) -> str | None:
    try:
        data = _get(f"{API_ROOT}/repos/{owner}/{name}/readme")
    except GithubError:
        return None
    content = data.get("content")  # type: ignore[union-attr]
    if not content:
        return None
    try:
        return base64.b64decode(content).decode("utf-8", errors="ignore")
    except (ValueError, UnicodeDecodeError):
        return None


def get_tree_paths(owner: str, name: str, branch: str) -> list[str]:
    try:
        data = _get(f"{API_ROOT}/repos/{owner}/{name}/git/trees/{branch}?recursive=1")
    except GithubError:
        return []
    tree = data.get("tree", []) if isinstance(data, dict) else []
    return [item["path"] for item in tree if item.get("type") == "blob"]


def list_user_repos(username: str) -> list[dict]:
    repos: list[dict] = []
    page = 1
    while True:
        batch = _get(f"{API_ROOT}/users/{username}/repos?per_page=100&page={page}&type=owner")
        if not isinstance(batch, list) or not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return repos

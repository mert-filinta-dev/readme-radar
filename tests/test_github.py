import base64
import json
import urllib.error

import pytest

from readmeradar import github


class _FakeResponse:
    def __init__(self, payload):
        self._body = json.dumps(payload).encode("utf-8")

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_get_repo_parses_json(monkeypatch):
    monkeypatch.setattr(github.urllib.request, "urlopen", lambda *a, **k: _FakeResponse({"name": "demo"}))
    assert github.get_repo("octocat", "demo") == {"name": "demo"}


def test_get_readme_text_decodes_base64(monkeypatch):
    encoded = base64.b64encode(b"# hello").decode("ascii")
    monkeypatch.setattr(github.urllib.request, "urlopen", lambda *a, **k: _FakeResponse({"content": encoded}))
    assert github.get_readme_text("octocat", "demo") == "# hello"


def test_get_readme_text_returns_none_on_404(monkeypatch):
    def _raise(*a, **k):
        raise urllib.error.HTTPError("url", 404, "not found", {}, None)

    monkeypatch.setattr(github.urllib.request, "urlopen", _raise)
    assert github.get_readme_text("octocat", "demo") is None


def test_rate_limit_raises_github_error(monkeypatch):
    def _raise(*a, **k):
        raise urllib.error.HTTPError("url", 403, "forbidden", {}, None)

    monkeypatch.setattr(github.urllib.request, "urlopen", _raise)
    with pytest.raises(github.GithubError, match="rate limit"):
        github.get_repo("octocat", "demo")


def test_list_user_repos_stops_on_short_page(monkeypatch):
    monkeypatch.setattr(github.urllib.request, "urlopen", lambda *a, **k: _FakeResponse([{"name": "a"}]))
    repos = github.list_user_repos("octocat")
    assert repos == [{"name": "a"}]


def test_snapshots_for_user_skips_forks_and_profile_repo(monkeypatch):
    from readmeradar import remote

    fake_repos = [
        {"name": "OctoCat", "fork": False, "default_branch": "main"},
        {"name": "forked-lib", "fork": True, "default_branch": "main"},
        {"name": "real-project", "fork": False, "default_branch": "main"},
    ]
    monkeypatch.setattr(github, "list_user_repos", lambda user: fake_repos)
    monkeypatch.setattr(github, "get_tree_paths", lambda u, n, b: [])
    monkeypatch.setattr(github, "get_readme_text", lambda u, n: "# Real Project")

    pairs = remote.snapshots_for_user("octocat")
    assert [repo["name"] for repo, _ in pairs] == ["real-project"]

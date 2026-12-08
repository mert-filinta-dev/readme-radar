"""Composes github.py + snapshot.py to build a RepoSnapshot for a remote repo."""

from __future__ import annotations

from . import github
from .snapshot import RepoSnapshot, from_github_api


def snapshot_for_repo(owner: str, name: str) -> RepoSnapshot:
    repo_json = github.get_repo(owner, name)
    branch = repo_json.get("default_branch", "main")
    tree_paths = github.get_tree_paths(owner, name, branch)
    readme_text = github.get_readme_text(owner, name)
    return from_github_api(repo_json, tree_paths, readme_text)


def snapshots_for_user(username: str) -> list[tuple[dict, RepoSnapshot]]:
    """Returns (raw_repo_json, snapshot) pairs for every non-fork, non-profile public repo."""
    out = []
    user_lower = username.lower()
    for repo_json in github.list_user_repos(username):
        if repo_json.get("fork"):
            continue
        name = repo_json["name"]
        if name.lower() == user_lower:
            continue
        branch = repo_json.get("default_branch", "main")
        tree_paths = github.get_tree_paths(username, name, branch)
        readme_text = github.get_readme_text(username, name)
        out.append((repo_json, from_github_api(repo_json, tree_paths, readme_text)))
    return out

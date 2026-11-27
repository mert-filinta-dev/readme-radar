"""Builds a RepoSnapshot: the small, source-agnostic view of a repo that every
check runs against. A local checkout and a remote GitHub repo produce the same
shape, so the checks in checks.py never need to know which one they got.
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class RepoSnapshot:
    name: str
    files: list[str] = field(default_factory=list)
    readme_text: str | None = None
    description: str | None = None
    topics: list[str] = field(default_factory=list)
    last_push_days_ago: float | None = None
    license_present: bool = False

    def has_file(self, *candidates: str) -> bool:
        lower = {f.lower() for f in self.files}
        return any(c.lower() in lower for c in candidates)

    def has_dir(self, *names: str) -> bool:
        lowered = names
        for f in self.files:
            parts = f.replace("\\", "/").split("/")
            if len(parts) > 1 and parts[0].lower() in {n.lower() for n in lowered}:
                return True
        return False

    def has_path_containing(self, substring: str) -> bool:
        substring = substring.lower()
        return any(substring in f.lower() for f in self.files)


_SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", ".mypy_cache", ".pytest_cache"}

_README_NAMES = ("readme.md", "readme.rst", "readme.txt", "readme")
_LICENSE_NAMES = ("license", "license.md", "license.txt", "copying")


def from_local_path(path: str | Path) -> RepoSnapshot:
    """Build a snapshot by walking a directory on disk."""
    root = Path(path).resolve()
    files: list[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in _SKIP_DIRS]
        rel_dir = Path(dirpath).relative_to(root)
        for fname in filenames:
            rel = fname if rel_dir == Path(".") else str(rel_dir / fname)
            files.append(rel.replace("\\", "/"))

    readme_text = None
    for f in files:
        if f.lower() in _README_NAMES or f.lower().split("/")[-1] in _README_NAMES:
            try:
                readme_text = (root / f).read_text(encoding="utf-8", errors="ignore")
            except OSError:
                readme_text = None
            break

    license_present = any(f.lower() in _LICENSE_NAMES for f in files)

    last_push_days_ago = None
    git_dir = root / ".git"
    if git_dir.exists():
        try:
            newest = max((p.stat().st_mtime for p in git_dir.rglob("*") if p.is_file()), default=None)
            if newest is not None:
                last_push_days_ago = (time.time() - newest) / 86400
        except OSError:
            pass

    return RepoSnapshot(
        name=root.name,
        files=files,
        readme_text=readme_text,
        description=None,
        topics=[],
        last_push_days_ago=last_push_days_ago,
        license_present=license_present,
    )


def from_github_api(repo_json: dict, tree_paths: list[str], readme_text: str | None) -> RepoSnapshot:
    """Build a snapshot from GitHub REST API responses (see github.py)."""
    pushed_at = repo_json.get("pushed_at")
    last_push_days_ago = None
    if pushed_at:
        pushed = time.strptime(pushed_at, "%Y-%m-%dT%H:%M:%SZ")
        last_push_days_ago = (time.time() - time.mktime(pushed)) / 86400

    license_present = bool(repo_json.get("license")) or any(
        p.split("/")[-1].lower() in _LICENSE_NAMES for p in tree_paths
    )

    return RepoSnapshot(
        name=repo_json.get("name", "unknown"),
        files=tree_paths,
        readme_text=readme_text,
        description=repo_json.get("description"),
        topics=repo_json.get("topics") or [],
        last_push_days_ago=last_push_days_ago,
        license_present=license_present,
    )

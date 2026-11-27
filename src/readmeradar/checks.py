"""Individual, independent checks run against a RepoSnapshot.

Each check is a small function: snapshot -> CheckResult. Weights are tuned so
that a repo with a README, a license, tests, topics and recent activity lands
in the 90s, and a bare "just code, no docs" repo lands under 40.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from .snapshot import RepoSnapshot

README_SECTION_HINTS = ("install", "usage", "example", "quick start", "getting started")
CI_PATH_HINTS = (".github/workflows", ".gitlab-ci", "azure-pipelines", ".circleci")
DEP_FILES = ("requirements.txt", "pyproject.toml", "package.json", "setup.py", "setup.cfg", "pipfile", "cargo.toml", "go.mod")
TEST_DIR_HINTS = ("tests", "test", "__tests__", "spec")


@dataclass
class CheckResult:
    id: str
    label: str
    weight: int
    passed: bool
    advice: str = ""

    @property
    def points(self) -> float:
        return self.weight if self.passed else 0.0


def check_readme_exists(snap: RepoSnapshot) -> CheckResult:
    passed = bool(snap.readme_text and snap.readme_text.strip())
    return CheckResult(
        "readme_exists", "README present", 15, passed,
        "" if passed else "Add a README.md - it's the first (and often only) thing visitors read.",
    )


def check_readme_substance(snap: RepoSnapshot) -> CheckResult:
    text = (snap.readme_text or "").lower()
    passed = len(text) >= 300 and sum(h in text for h in README_SECTION_HINTS) >= 1
    return CheckResult(
        "readme_substance", "README has usage/install/example section", 15, passed,
        "" if passed else "Add at least one of: Installation, Usage, Quick Start or Example - "
        "visitors decide in seconds whether to keep reading.",
    )


def check_description(snap: RepoSnapshot) -> CheckResult:
    passed = bool(snap.description and snap.description.strip())
    return CheckResult(
        "description", "Repo description set", 10, passed,
        "" if passed else "Set a one-line description in the repo settings - it shows up in search "
        "results and your profile, and GitHub's own repo search weighs it.",
    )


def check_topics(snap: RepoSnapshot) -> CheckResult:
    passed = len(snap.topics) >= 3
    return CheckResult(
        "topics", "At least 3 topics tagged", 10, passed,
        "" if passed else "Add topics (repo Settings > Topics). Without them your repo is invisible "
        "to GitHub's topic search and the 'explore' feed.",
    )


def check_license(snap: RepoSnapshot) -> CheckResult:
    passed = snap.license_present
    return CheckResult(
        "license", "LICENSE file present", 10, passed,
        "" if passed else "Add a LICENSE (MIT is a safe default). No license means legally nobody "
        "else can safely reuse or contribute to your code.",
    )


def check_tests(snap: RepoSnapshot) -> CheckResult:
    passed = snap.has_dir(*TEST_DIR_HINTS) or any("test_" in f.lower() or f.lower().endswith("_test.py") for f in snap.files)
    return CheckResult(
        "tests", "Has a tests directory or test files", 15, passed,
        "" if passed else "Add a tests/ folder with at least a few tests - it's the single strongest "
        "signal that a repo isn't a one-off script.",
    )


def check_ci(snap: RepoSnapshot) -> CheckResult:
    passed = any(snap.has_path_containing(hint) for hint in CI_PATH_HINTS)
    return CheckResult(
        "ci", "CI configuration present", 10, passed,
        "" if passed else "Add a CI workflow (e.g. .github/workflows/test.yml) that runs your tests "
        "on push - a green badge is free trust.",
    )


def check_dependency_manifest(snap: RepoSnapshot) -> CheckResult:
    passed = snap.has_file(*DEP_FILES)
    return CheckResult(
        "dependencies", "Dependency manifest present", 5, passed,
        "" if passed else "Add a requirements.txt / pyproject.toml so 'pip install -r requirements.txt' "
        "just works for a stranger.",
    )


def check_visual(snap: RepoSnapshot) -> CheckResult:
    text = (snap.readme_text or "").lower()
    passed = any(ext in text for ext in (".png", ".gif", ".jpg", ".jpeg", ".svg", "!["))
    return CheckResult(
        "visual", "README has an image/GIF", 5, passed,
        "" if passed else "Add one screenshot or GIF to the README - repos with an image in the "
        "first screen get dramatically more stars than text-only ones.",
    )


def check_recent_activity(snap: RepoSnapshot) -> CheckResult:
    passed = snap.last_push_days_ago is not None and snap.last_push_days_ago <= 180
    return CheckResult(
        "activity", "Pushed to within the last 6 months", 5, passed,
        "" if passed else "Push something, even a small fix - visitors treat a stale repo as abandoned.",
    )


ALL_CHECKS: list[Callable[[RepoSnapshot], CheckResult]] = [
    check_readme_exists,
    check_readme_substance,
    check_description,
    check_topics,
    check_license,
    check_tests,
    check_ci,
    check_dependency_manifest,
    check_visual,
    check_recent_activity,
]


def run_all(snap: RepoSnapshot) -> list[CheckResult]:
    return [check(snap) for check in ALL_CHECKS]

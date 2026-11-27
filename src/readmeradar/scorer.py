"""Aggregates CheckResults into a score and letter grade."""

from __future__ import annotations

from dataclasses import dataclass

from .checks import CheckResult, run_all
from .snapshot import RepoSnapshot

_GRADE_BANDS = (
    (90, "A"),
    (75, "B"),
    (60, "C"),
    (40, "D"),
)


def grade_for(score: float) -> str:
    for threshold, letter in _GRADE_BANDS:
        if score >= threshold:
            return letter
    return "F"


@dataclass
class RepoReport:
    name: str
    score: float
    grade: str
    results: list[CheckResult]

    @property
    def top_fixes(self) -> list[CheckResult]:
        """Failed checks, worth the most points first — the highest-leverage fixes."""
        return sorted((r for r in self.results if not r.passed), key=lambda r: -r.weight)


def score_snapshot(snap: RepoSnapshot) -> RepoReport:
    results = run_all(snap)
    total = sum(r.points for r in results)
    return RepoReport(name=snap.name, score=total, grade=grade_for(total), results=results)

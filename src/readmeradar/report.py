"""Formats RepoReports as plain text (terminal) or JSON. No color-library
dependency: a handful of ANSI codes, skipped automatically when not useful."""

from __future__ import annotations

import json
import sys

from .scorer import RepoReport

_GREEN, _RED, _YELLOW, _BOLD, _RESET = "\033[32m", "\033[31m", "\033[33m", "\033[1m", "\033[0m"


def _color(text: str, code: str) -> str:
    if not sys.stdout.isatty():
        return text
    return f"{code}{text}{_RESET}"


def _grade_color(grade: str) -> str:
    return {"A": _GREEN, "B": _GREEN, "C": _YELLOW, "D": _RED, "F": _RED}.get(grade, "")


def render_single(report: RepoReport) -> str:
    lines = []
    header = f"{report.name}  -  {report.score:.0f}/100  ({report.grade})"
    lines.append(_color(header, _BOLD + _grade_color(report.grade)))
    lines.append("")
    for r in report.results:
        mark = _color("[x]", _GREEN) if r.passed else _color("[ ]", _RED)
        lines.append(f"  {mark}  [{r.weight:>2}pt] {r.label}")
        if not r.passed and r.advice:
            lines.append(f"       {_color('->', _YELLOW)} {r.advice}")
    if report.top_fixes:
        lines.append("")
        lines.append(_color("Highest-leverage next step:", _BOLD))
        top = report.top_fixes[0]
        lines.append(f"  {top.label} (+{top.weight}pt) - {top.advice}")
    return "\n".join(lines)


def render_leaderboard(reports: list[RepoReport]) -> str:
    ranked = sorted(reports, key=lambda r: -r.score)
    name_width = max((len(r.name) for r in ranked), default=4)
    lines = [_color(f"{'repo'.ljust(name_width)}  score  grade  top fix", _BOLD)]
    for r in ranked:
        fix = r.top_fixes[0].label if r.top_fixes else "-"
        grade_txt = _color(r.grade, _grade_color(r.grade))
        lines.append(f"{r.name.ljust(name_width)}  {r.score:5.0f}  {grade_txt:>5}  {fix}")
    return "\n".join(lines)


def to_json(reports: list[RepoReport]) -> str:
    payload = [
        {
            "name": r.name,
            "score": r.score,
            "grade": r.grade,
            "checks": [
                {"id": c.id, "label": c.label, "weight": c.weight, "passed": c.passed, "advice": c.advice}
                for c in r.results
            ],
        }
        for r in reports
    ]
    return json.dumps(payload, indent=2, ensure_ascii=False)

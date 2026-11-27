from __future__ import annotations

import argparse
import sys

from . import __version__, report
from .github import GithubError
from .remote import snapshot_for_repo, snapshots_for_user
from .scorer import score_snapshot
from .snapshot import from_local_path


def _cmd_check(args: argparse.Namespace) -> int:
    try:
        if args.repo:
            owner, _, name = args.repo.partition("/")
            if not name:
                print("Expected --repo in 'owner/name' form", file=sys.stderr)
                return 2
            snap = snapshot_for_repo(owner, name)
        else:
            snap = from_local_path(args.path)
    except GithubError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    rep = score_snapshot(snap)
    if args.json:
        print(report.to_json([rep]))
    else:
        print(report.render_single(rep))
    return 0


def _cmd_scan(args: argparse.Namespace) -> int:
    try:
        pairs = snapshots_for_user(args.username)
    except GithubError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if not pairs:
        print(f"No public, non-fork repos found for '{args.username}'.")
        return 0

    reports = [score_snapshot(snap) for _, snap in pairs]
    if args.json:
        print(report.to_json(reports))
    else:
        print(report.render_leaderboard(reports))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="readmeradar", description="Score a repo's first-impression health.")
    parser.add_argument("--version", action="version", version=f"readme-radar {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    check = sub.add_parser("check", help="Score one repo (local path, or --repo owner/name on GitHub).")
    check.add_argument("path", nargs="?", default=".", help="Local path to check (default: current directory).")
    check.add_argument("--repo", help="GitHub repo as owner/name, checked remotely instead of locally.")
    check.add_argument("--json", action="store_true", help="Print machine-readable JSON instead of a report.")
    check.set_defaults(func=_cmd_check)

    scan = sub.add_parser("scan", help="Score every public repo for a GitHub username, as a leaderboard.")
    scan.add_argument("username", help="GitHub username to scan.")
    scan.add_argument("--json", action="store_true", help="Print machine-readable JSON instead of a table.")
    scan.set_defaults(func=_cmd_scan)

    return parser


def main(argv: list[str] | None = None) -> int:
    # Some terminals (classic Windows consoles in particular) use a legacy
    # single-byte codepage that can't encode the typographic characters below;
    # fall back to replacing them rather than crashing mid-report.
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure:
            reconfigure(errors="replace")

    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())

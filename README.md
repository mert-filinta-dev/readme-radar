# readme-radar

Scores a repo's *first impression* — the handful of things a stranger checks
in the first 10 seconds before deciding whether to star it, clone it, or
close the tab. Works on a local checkout or any public GitHub repo, with
zero dependencies.

```
$ readmeradar check --repo octocat/Hello-World

Hello-World  -  25/100  (F)

  [x]  [15pt] README present
  [ ]  [15pt] README has usage/install/example section
       -> Add at least one of: Installation, Usage, Quick Start or Example - visitors decide in seconds whether to keep reading.
  [x]  [10pt] Repo description set
  [ ]  [10pt] At least 3 topics tagged
  [ ]  [10pt] LICENSE file present
  [ ]  [15pt] Has a tests directory or test files
  [ ]  [10pt] CI configuration present
  [ ]  [ 5pt] Dependency manifest present
  [ ]  [ 5pt] README has an image/GIF
  [ ]  [ 5pt] Pushed to within the last 6 months

Highest-leverage next step:
  README has usage/install/example section (+15pt) - Add at least one of: Installation, Usage, Quick Start or Example - visitors decide in seconds whether to keep reading.
```

```
$ readmeradar scan mert-filinta-dev
repo                          score  grade  top fix
steel-surface-inspector          90      A  CI configuration present
turkce-destek-siniflandirici     80      B  CI configuration present
bbc-turkce-scraper               60      C  Has a tests directory or test files
python-log-analyzer              60      C  Has a tests directory or test files
Algorithm-Analysis-2025          35      F  README has usage/install/example section
```

## Why

Most repos that never get a star aren't bad — they're just missing the
cheap signals that make a stranger trust them in a glance: a real README
section, a license, a topic tag, some tests, a green CI badge. This tool
checks for exactly those signals and tells you which one to fix first for
the biggest score gain.

## What it checks

| Check | Points |
|---|---:|
| README present | 15 |
| README has an Installation/Usage/Example section | 15 |
| Has a tests directory or test files | 15 |
| Repo description set | 10 |
| At least 3 topics tagged | 10 |
| LICENSE file present | 10 |
| CI configuration present | 10 |
| Dependency manifest present (`requirements.txt`, `pyproject.toml`, ...) | 5 |
| README has an image or GIF | 5 |
| Pushed within the last 6 months | 5 |

Each failed check comes with one concrete, specific fix — not generic advice.

## Install

Requires Python 3.10+. No third-party packages for normal use.

```bash
pip install -e .
```

## Usage

```bash
# Score a local checkout
readmeradar check .

# Score any public GitHub repo, no local clone needed
readmeradar check --repo pallets/flask

# Score every public repo on an account, ranked as a leaderboard
readmeradar scan torvalds

# Machine-readable output for scripting/CI
readmeradar check . --json
```

Remote lookups use the public GitHub API (60 requests/hour, unauthenticated).
Set `GITHUB_TOKEN` to raise that limit — no scopes needed, read-only public
data is enough.

## How it works

A `RepoSnapshot` (`src/readmeradar/snapshot.py`) is the one shape every check
runs against — a flat file list, README text, description, topics, license
and last-push age. Local checkouts and the GitHub API both get normalized
into that same shape, so every check in `checks.py` is a plain, independently
testable `snapshot -> CheckResult` function with no knowledge of where the
data came from.

## Development

```bash
pip install -e ".[dev]"
pytest
```

## License

MIT

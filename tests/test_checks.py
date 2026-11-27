from readmeradar.checks import run_all
from readmeradar.snapshot import RepoSnapshot


def _ids(results):
    return {r.id: r.passed for r in results}


def test_bare_repo_fails_most_checks():
    snap = RepoSnapshot(name="bare", files=["main.py"])
    results = _ids(run_all(snap))
    assert results["readme_exists"] is False
    assert results["license"] is False
    assert results["tests"] is False
    assert results["topics"] is False


def test_well_equipped_repo_passes_everything_it_can():
    readme = (
        "# cool-project\n\n"
        "A tool that does things, built because the existing options were "
        "either too slow or too heavy for a quick one-off task.\n\n"
        "## Installation\n\npip install cool-project\n\n"
        "## Usage\n\n```\ncool-project run --fast --output report.json\n```\n\n"
        "It prints a short summary and writes the full report to disk.\n\n"
        "![demo](docs/demo.gif)\n"
    )
    snap = RepoSnapshot(
        name="cool-project",
        files=[
            "README.md",
            "LICENSE",
            "requirements.txt",
            "tests/test_main.py",
            ".github/workflows/ci.yml",
            "src/main.py",
        ],
        readme_text=readme,
        description="A tool that does things, fast.",
        topics=["python", "cli", "automation"],
        last_push_days_ago=1.0,
        license_present=True,
    )
    results = _ids(run_all(snap))
    assert all(results.values()), results


def test_readme_substance_requires_a_real_section_not_just_length():
    snap = RepoSnapshot(name="x", files=["README.md"], readme_text="lorem " * 100)
    results = _ids(run_all(snap))
    assert results["readme_exists"] is True
    assert results["readme_substance"] is False


def test_tests_check_matches_test_prefixed_files_without_a_tests_dir():
    snap = RepoSnapshot(name="x", files=["test_main.py", "main.py"])
    results = _ids(run_all(snap))
    assert results["tests"] is True


def test_topics_require_at_least_three():
    snap = RepoSnapshot(name="x", files=[], topics=["python", "cli"])
    results = _ids(run_all(snap))
    assert results["topics"] is False
    snap.topics.append("automation")
    results = _ids(run_all(snap))
    assert results["topics"] is True

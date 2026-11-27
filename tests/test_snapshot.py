import time

from readmeradar.snapshot import from_github_api, from_local_path


def test_from_local_path_reads_readme_and_license(tmp_path):
    (tmp_path / "README.md").write_text("# hi\n\n## Usage\n\nrun it")
    (tmp_path / "LICENSE").write_text("MIT")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("print('hi')")

    snap = from_local_path(tmp_path)

    assert snap.readme_text is not None and "Usage" in snap.readme_text
    assert snap.license_present is True
    assert "src/main.py" in snap.files
    assert "README.md" in snap.files


def test_from_local_path_skips_git_internals(tmp_path):
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "config").write_text("junk")
    (tmp_path / "main.py").write_text("x = 1")

    snap = from_local_path(tmp_path)

    assert all(not f.startswith(".git/") for f in snap.files)


def test_from_github_api_parses_pushed_at_into_days_ago():
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    repo_json = {"name": "demo", "description": "d", "topics": ["a"], "pushed_at": now, "license": {"key": "mit"}}
    snap = from_github_api(repo_json, tree_paths=["README.md"], readme_text="# demo")

    assert snap.name == "demo"
    assert snap.description == "d"
    assert snap.license_present is True
    assert snap.last_push_days_ago is not None
    assert snap.last_push_days_ago < 1

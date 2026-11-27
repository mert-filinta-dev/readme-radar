import json

from readmeradar.cli import main


def test_check_local_path_json(tmp_path, capsys):
    (tmp_path / "README.md").write_text("# demo\n\n## Usage\n\nrun it " * 10)
    (tmp_path / "LICENSE").write_text("MIT")

    code = main(["check", str(tmp_path), "--json"])
    out = json.loads(capsys.readouterr().out)

    assert code == 0
    assert out[0]["name"] == tmp_path.name
    assert any(c["id"] == "readme_exists" and c["passed"] for c in out[0]["checks"])


def test_check_local_path_text_report(tmp_path, capsys):
    (tmp_path / "main.py").write_text("print(1)")

    code = main(["check", str(tmp_path)])
    out = capsys.readouterr().out

    assert code == 0
    assert "/100" in out
    assert "Highest-leverage next step" in out


def test_check_requires_owner_slash_name_for_repo(capsys):
    code = main(["check", ".", "--repo", "not-a-valid-repo-spec"])
    err = capsys.readouterr().err
    assert code == 2
    assert "owner/name" in err


def test_version_flag(capsys):
    try:
        main(["--version"])
    except SystemExit as exc:
        assert exc.code == 0
    out = capsys.readouterr().out
    assert "readme-radar" in out

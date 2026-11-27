from readmeradar.scorer import grade_for, score_snapshot
from readmeradar.snapshot import RepoSnapshot


def test_grade_bands():
    assert grade_for(95) == "A"
    assert grade_for(90) == "A"
    assert grade_for(89.9) == "B"
    assert grade_for(60) == "C"
    assert grade_for(39) == "F"


def test_score_snapshot_sums_passed_weights():
    snap = RepoSnapshot(
        name="x",
        files=["README.md", "LICENSE"],
        readme_text="# x\n\n## Usage\n\n" + ("word " * 60),
        license_present=True,
    )
    rep = score_snapshot(snap)
    assert rep.name == "x"
    assert 0 < rep.score < 100
    passed_ids = {r.id for r in rep.results if r.passed}
    assert "readme_exists" in passed_ids
    assert "license" in passed_ids
    assert "topics" not in passed_ids


def test_top_fixes_sorted_by_weight_descending():
    snap = RepoSnapshot(name="bare", files=["main.py"])
    rep = score_snapshot(snap)
    weights = [f.weight for f in rep.top_fixes]
    assert weights == sorted(weights, reverse=True)

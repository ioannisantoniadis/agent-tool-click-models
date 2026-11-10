"""The paper's figures plot the result files' curves, unchanged (CLAUDE.md rule 3)."""

import json
from pathlib import Path

import pytest

from clickmodels import figures

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


def test_curves_are_the_result_files_values():
    cv = figures.curves(RESULTS)
    e0b = json.loads((RESULTS / "E0b_fit.json").read_text())
    c = e0b["models"]["sonnet-5.5"]["by_K"]["20"]
    s = cv["e0b"]["K20"]["models"]["sonnet-5.5"]
    assert s["positions"] == ["1", "2", "3", "4", "5", "6-10", "11-15", "16-20"]
    assert s["beta"] == [c["beta"][p] for p in s["positions"]]
    assert s["hi"] == [c["beta_hi"][p] for p in s["positions"]]
    assert s["p"] == c["position_lrt"]["p"]
    e1 = json.loads((RESULTS / "E1_h1.json").read_text())
    c = e1["models"]["qwen3.5-9b"]["h1_cells"]["K5/50"]
    q = cv["e1"]["K5/50"]["models"]["qwen3.5-9b"]
    assert q["positions"] == ["1", "2", "3", "4", "5"]
    assert q["lo"] == [c["pooled"]["beta_lo"][p] for p in q["positions"]]
    assert q["p"] == c["position_lrt"]["p"]
    assert set(cv["e1"]) == {"K5/hard", "K5/50", "K20/hard", "K20/50"}
    for panel in cv["e1"].values():
        for m in panel["models"].values():
            assert m["beta"][0] == 0.0 and all(lo <= b <= hi for lo, b, hi in zip(m["lo"], m["beta"], m["hi"]))


def test_refuses_dry_run(tmp_path):
    for f in RESULTS.glob("*.json"):
        (tmp_path / f.name).write_text(f.read_text())
    d = json.loads((tmp_path / "E0b_fit.json").read_text())
    d["dry_run"] = True
    (tmp_path / "E0b_fit.json").write_text(json.dumps(d))
    with pytest.raises(ValueError, match="dry run"):
        figures.curves(tmp_path)


def test_committed_figure_data_is_current():
    committed = json.loads((ROOT / "paper/figures/curves.json").read_text())
    assert committed == figures.curves(RESULTS), "paper/figures is stale: run scripts/18_figures.py"

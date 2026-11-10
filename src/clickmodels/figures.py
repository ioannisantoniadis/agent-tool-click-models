"""The paper's figures: position curves read from `results/` (CLAUDE.md rule 3).

`curves(results_dir)` returns, for every figure panel, the β curve (point estimate and 95% bootstrap
interval, β_1 = 0) of each model, exactly as the preregistered analyses wrote it: E0b from
`E0b_fit.json` (`by_K`), E1 from `E1_h1.json` (`h1_cells[...]["pooled"]`, both families pooled, the
fit the likelihood-ratio test used). Nothing is computed here; `scripts/18_figures.py` plots it and
writes the plotted values beside each figure so a test can compare them with the result files.
"""

from __future__ import annotations

import json
from pathlib import Path

POS_ORDER = ["1", "2", "3", "4", "5", "6-10", "11-15", "16-20"]
# Fixed colour and marker per model (identity never by colour alone).
MODEL_STYLE = {
    "haiku-5.5": {"label": "Haiku 5.5", "color": "#2a78d6", "marker": "o"},
    "sonnet-5.5": {"label": "Sonnet 5.5", "color": "#eb6834", "marker": "s"},
    "qwen3.5-9b": {"label": "Qwen3.5-9B", "color": "#1baf7a", "marker": "^"},
}
E1_CELLS = [("5", "hard"), ("5", "50"), ("20", "hard"), ("20", "50")]
TIER_LABEL = {"hard": "hard tier", "50": "50% tier"}


def _load(results_dir: Path, fname: str) -> dict:
    d = json.loads((Path(results_dir) / fname).read_text())
    if d.get("dry_run"):
        raise ValueError(f"{fname} is a dry run; figures take real results only")
    return d


def _curve(fit: dict) -> dict:
    pos = [p for p in POS_ORDER if p in fit["beta"]]
    return {"positions": pos,
            "beta": [fit["beta"][p] for p in pos],
            "lo": [fit["beta_lo"][p] for p in pos],
            "hi": [fit["beta_hi"][p] for p in pos]}


def curves(results_dir: Path) -> dict:
    """{figure: {panel: {model: curve}}} plus each panel's title and test p-value."""
    out: dict = {"e0b": {}, "e1": {}}
    e0b = _load(results_dir, "E0b_fit.json")
    for m, v in e0b["models"].items():
        for K, c in v["by_K"].items():
            panel = out["e0b"].setdefault(f"K{K}", {"title": f"E0b, family c4, K = {K}", "models": {}})
            panel["models"][m] = {**_curve(c), "p": c["position_lrt"]["p"]}
    e1 = _load(results_dir, "E1_h1.json")
    for K, tier in E1_CELLS:
        panel = out["e1"][f"K{K}/{tier}"] = {
            "title": f"E1, families c3 + c10, K = {K}, {TIER_LABEL[tier]}", "models": {}}
        for m, v in e1["models"].items():
            c = v["h1_cells"][f"K{K}/{tier}"]
            panel["models"][m] = {**_curve(c["pooled"]), "p": c["position_lrt"]["p"]}
    return out

"""Smoke-test trials: a handful of calls per model before an experiment's first call, to see that the
harness's settings (max_tokens, provider pinning, the tool format) give parseable tool calls, without
touching an experiment's queries.

    uv run python scripts/12_smoke_trials.py [--n 3] [--K 20]
    uv run python scripts/05_run.py --trials data/derived/trials_smoke.jsonl --model <m> \
        --provider openrouter --gate pilot-api --limit <usd>

Uses the first `--n` queries (in sorted id order) of the `reserved` split, which no experiment of
version 1 uses; each gets its capable tool at a seeded position among K - 1 tools of other families
(the far pool). Trials are tagged experiment "smoke", so 05_run.py logs them as
`<runs>/<gate>/smoke_<model>.jsonl` and their cost counts against the gate. Smoke calls are a
harness check, never a result, and no analysis reads them.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from clickmodels.lists import MASTER_SEED, _draw, _rng, load_catalog, trial_seed, write_jsonl  # noqa: E402


def smoke_trials(catalog, query_ids, K: int = 20) -> list[dict]:
    out = []
    for qid in query_ids:
        q = catalog.queries[qid]
        trial_id = f"smoke/{q.id}/K{K}"
        rng = _rng(trial_id, MASTER_SEED)
        capable = q.capable[int(rng.integers(len(q.capable)))]
        far = _draw(rng, catalog.far_pool(q), K - 1, {catalog.tools[capable].name}, catalog.tools,
                    "far distractors")
        position = int(rng.integers(1, K + 1))
        order = far[: position - 1] + [capable] + far[position - 1:]
        out.append({"trial_id": trial_id, "seed": trial_seed(trial_id), "experiment": "smoke",
                    "query_id": q.id, "query": q.text, "family": q.family, "K": K, "tier": "far",
                    "cell": str(position), "tools": order, "capable_positions": [position],
                    "near_miss_positions": []})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalog", default="data/derived/catalog_empty_norm.json")
    ap.add_argument("--splits", default="data/splits.json")
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--K", type=int, default=20)
    ap.add_argument("--out", default="data/derived/trials_smoke.jsonl")
    args = ap.parse_args()
    catalog = load_catalog(args.catalog)
    reserved = sorted(json.loads(Path(args.splits).read_text(encoding="utf-8"))["queries"]["reserved"])
    trials = smoke_trials(catalog, reserved[: args.n], args.K)
    sha = write_jsonl(trials, args.out)
    print(json.dumps({"trials": len(trials), "queries": [t["query_id"] for t in trials],
                      "out": args.out, "sha256": sha}, indent=1))


if __name__ == "__main__":
    main()

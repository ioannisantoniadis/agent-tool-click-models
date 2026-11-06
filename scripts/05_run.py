"""Run trials against a model and append every call to a JSONL log.

    uv run python scripts/05_run.py --model haiku-5.5 --provider mock          # dry run, no network
    uv run python scripts/05_run.py --model haiku-5.5 --provider openrouter --gate pilot-api --limit 30

A paid run (`--provider openrouter`) needs `--gate`, whose id must be under `approved` in STATUS.md
with a limit of at least `--limit`; spend already logged under that gate (every *.jsonl in its run
directory, all models) counts against the limit, and the run stops before the call that would cross
it (`clickmodels.harness.Budget`). Before a paid run the model is checked against OpenRouter's
public model list (free; `clickmodels.model_check`) and the run refuses to start if the id, the
pinned provider or the price bound is wrong. Re-running resumes: trials already in the log are skipped.
"""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from clickmodels import harness, model_check  # noqa: E402
from clickmodels.lists import load_catalog  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def approved_limit(gate: str, status_path=ROOT / "STATUS.md") -> float | None:
    """The USD limit of `gate` under `approved` in STATUS.md's front matter, or None."""
    text = Path(status_path).read_text(encoding="utf-8")
    front = text.split("---")[1]
    block = front.split("\napproved:", 1)[1] if "\napproved:" in front else ""
    for line in block.splitlines():
        m = re.search(r"\bid:\s*([\w-]+)\s*,.*?\blimit:\s*\$?([0-9.]+)", line)
        if m and m.group(1) == gate:
            return float(m.group(2))
    return None


def logged_spend(run_dir: Path) -> float:
    """USD spent by every call log in `run_dir` (06_parse.py's *.parsed.jsonl files are not logs)."""
    total = 0.0
    for path in run_dir.glob("*.jsonl"):
        if path.name.endswith(".parsed.jsonl"):
            continue
        with open(path, encoding="utf-8") as f:
            total += sum(json.loads(line)["cost_usd"] for line in f if line.strip())
    return total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", default="data/derived/trials_E0.jsonl")
    ap.add_argument("--catalog", default="data/derived/catalog_empty_norm.json")
    ap.add_argument("--model", required=True, choices=sorted(harness.MODELS))
    ap.add_argument("--provider", required=True, choices=["mock", "openrouter"])
    ap.add_argument("--gate", help="approved STATUS.md request id (required for a paid run)")
    ap.add_argument("--limit", type=float, help="USD limit for this gate (<= the approved limit)")
    ap.add_argument("--first", type=int, help="run only the first N trials")
    ap.add_argument("--runs", default="data/derived/runs")
    ap.add_argument("--workers", type=int, default=1,
                    help="calls in flight at once (each reserves its worst case against the limit)")
    args = ap.parse_args()

    catalog = load_catalog(args.catalog)
    with open(args.trials, encoding="utf-8") as f:
        trials = [json.loads(line) for line in f if line.strip()]
    if args.first:
        trials = trials[: args.first]
    model = harness.MODELS[args.model]
    experiment = trials[0]["experiment"]

    if args.provider == "mock":
        run_dir = Path(args.runs) / "dryrun"
        capable = frozenset(catalog.tools[t].name for q in catalog.queries.values() for t in q.capable)
        transport = harness.MockTransport(capable_names=capable)
        budget = harness.Budget(limit=args.limit if args.limit is not None else 1e9)
        sleep = lambda s: None  # noqa: E731
    else:
        if not args.gate or args.limit is None:
            sys.exit("a paid run needs --gate and --limit")
        approved = approved_limit(args.gate)
        if approved is None:
            sys.exit(f"gate {args.gate!r} is not under `approved` in STATUS.md")
        if args.limit > approved:
            sys.exit(f"--limit ${args.limit} is above the approved ${approved}")
        check = model_check.check_live(model)
        if not check["ok"]:
            sys.exit(f"model check failed for {model.key}: {check['problems']}")
        run_dir = Path(args.runs) / args.gate
        transport = harness.OpenRouterTransport()
        budget = harness.Budget(limit=args.limit, spent=logged_spend(run_dir))
        sleep = harness.time.sleep

    log_path = run_dir / f"{experiment}_{model.key}.jsonl"
    summary = harness.run(trials, catalog, model, transport, budget, log_path, sleep=sleep,
                          workers=args.workers)
    summary.update({"provider": args.provider, "model": model.id, "log": str(log_path)})
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()

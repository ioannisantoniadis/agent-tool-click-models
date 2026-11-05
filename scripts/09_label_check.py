"""The second-model capability check of the E0 and E1 queries (`clickmodels.labelcheck`).

    uv run python scripts/09_label_check.py --provider mock                          # dry run, no network
    uv run python scripts/09_label_check.py --provider openrouter --gate <id> --limit <usd>

A paid run needs `--gate`, an id under `approved` in STATUS.md with a limit of at least `--limit`;
spend already logged under that gate (every *.jsonl in its run directory) counts against the limit,
the model is checked against OpenRouter's public list first, a preflight refuses a run whose worst
case does not fit, and the run stops before the call that would cross the limit. Re-running resumes.

Writes the call log to <runs>/<dryrun|gate>/labelcheck_<model>.jsonl (not committed: it holds the
source's text) and the result, ids and counts only, to --out (default: data/label_check.json for a
paid run, <runs>/dryrun/label_check.json for a dry run).
"""

import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from clickmodels import harness, labelcheck, model_check  # noqa: E402
from clickmodels.lists import load_catalog  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def _run05():
    spec = importlib.util.spec_from_file_location("run05", ROOT / "scripts" / "05_run.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def logged(path: Path) -> dict:
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return {r["query_id"]: r for r in (json.loads(line) for line in f if line.strip())}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalog", default="data/derived/catalog_empty_norm.json")
    ap.add_argument("--splits", default="data/splits.json")
    ap.add_argument("--experiments", nargs="+", default=["E0", "E1"])
    ap.add_argument("--model", default="gpt-5-mini", choices=sorted(harness.MODELS))
    ap.add_argument("--provider", required=True, choices=["mock", "openrouter"])
    ap.add_argument("--gate")
    ap.add_argument("--limit", type=float)
    ap.add_argument("--min-capable", type=int, default=labelcheck.MIN_CAPABLE)
    ap.add_argument("--runs", default="data/derived/runs")
    ap.add_argument("--out")
    args = ap.parse_args()

    catalog = load_catalog(args.catalog)
    splits = json.loads(Path(args.splits).read_text(encoding="utf-8"))
    qids = [q for e in args.experiments for q in splits["queries"][e]]
    queries = [catalog.queries[q] for q in qids]
    model = harness.MODELS[args.model]

    if args.provider == "mock":
        run_dir = Path(args.runs) / "dryrun"
        capable = {q.text: {catalog.tools[t].name for t in q.capable} for q in queries}
        transport = labelcheck.MockJudge(capable_by_query=capable)
        budget = harness.Budget(limit=args.limit if args.limit is not None else 1e9)
        sleep = lambda s: None  # noqa: E731
        out = Path(args.out or run_dir / "label_check.json")
    else:
        run05 = _run05()
        if not args.gate or args.limit is None:
            sys.exit("a paid run needs --gate and --limit")
        approved = run05.approved_limit(args.gate)
        if approved is None:
            sys.exit(f"gate {args.gate!r} is not under `approved` in STATUS.md")
        if args.limit > approved:
            sys.exit(f"--limit ${args.limit} is above the approved ${approved}")
        check = model_check.check_live(model)
        if not check["ok"]:
            sys.exit(f"model check failed for {model.key}: {check['problems']}")
        run_dir = Path(args.runs) / args.gate
        transport = harness.OpenRouterTransport(timeout=300.0)
        budget = harness.Budget(limit=args.limit, spent=run05.logged_spend(run_dir))
        sleep = harness.time.sleep
        out = Path(args.out or ROOT / "data" / "label_check.json")

    log_path = run_dir / f"labelcheck_{model.key}.jsonl"
    done = logged(log_path)
    todo = [q for q in queries if q.id not in done]
    bodies = [labelcheck.build_request(q, catalog, model) for q in todo]
    worst = harness.preflight(bodies, model, budget)
    print(f"{len(todo)} calls to make, worst case ${worst:.2f}, spent so far ${budget.spent:.2f}",
          file=sys.stderr)
    stopped = None
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "a", encoding="utf-8") as log:
        for q, body in zip(todo, bodies):
            try:
                budget.check(harness.worst_case_cost(body, model))
            except harness.LimitReached as e:
                stopped = str(e)
                break
            response, errors = harness.call_with_retries(transport, body, sleep=sleep)
            cost = harness.actual_cost(response, model) if response is not None else 0.0
            budget.add(cost)
            rec = {"query_id": q.id, "model_key": model.key, "model_id": model.id,
                   "model_version": (response or {}).get("model"),
                   "request_sha256": harness.request_hash(body), "response": response,
                   "errors": errors, "missing": response is None, "cost_usd": cost,
                   "date": harness.datetime.now(harness.timezone.utc).isoformat(timespec="seconds")}
            log.write(json.dumps(rec, sort_keys=True) + "\n")
            log.flush()
            done[q.id] = rec

    results = [labelcheck.judge_query(q, catalog, done[q.id]["response"], args.min_capable)
               for q in queries if q.id in done]
    summary = labelcheck.summarise(results)
    versions = sorted({r["model_version"] for r in done.values() if r["model_version"]})
    report = {
        "dry_run": args.provider == "mock",
        "model": model.id, "model_versions": versions, "min_capable": args.min_capable,
        "experiments": args.experiments, "queries": len(queries), "judged": len(results),
        "stopped": stopped, "spent_usd_under_gate": round(budget.spent, 4),
        "log_sha256": hashlib.sha256(log_path.read_bytes()).hexdigest(),
        **summary,
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("dry_run", "queries", "judged", "stopped",
                                             "spent_usd_under_gate", "families")}, indent=1))
    print(f"excluded queries: {len(report['excluded_queries'])}; written to {out}")


if __name__ == "__main__":
    main()

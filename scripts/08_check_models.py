"""Check every harness model against OpenRouter's public model list (free GETs, no key, no calls).

    uv run python scripts/08_check_models.py [--models haiku-5.5 sonnet-5.5 ...] [--out data/model_check.json]

Writes, per model, whether it passes (`clickmodels.model_check`: id listed, pinned provider serves it
with tool calling, no price above the harness's bound) and what OpenRouter reports (canonical slug,
Hugging Face id, endpoints and prices). Exits 1 if any checked model fails. `05_run.py` runs the
same check for its model before a paid run.
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from clickmodels import harness, model_check  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=sorted(harness.MODELS))
    ap.add_argument("--out", default="data/model_check.json")
    args = ap.parse_args()

    listed = model_check.fetch_models()
    report = {"checked": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "source": model_check.BASE, "models": {}}
    for key in args.models:
        m = harness.MODELS[key]
        report["models"][key] = model_check.check_model(m, listed, model_check.fetch_endpoints(m.id))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    summary = {k: ("ok" if r["ok"] else r["problems"]) for k, r in report["models"].items()}
    print(json.dumps({"out": str(out), "models": summary}, indent=1))
    sys.exit(0 if all(r["ok"] for r in report["models"].values()) else 1)


if __name__ == "__main__":
    main()

"""Normalise tool descriptions (length and style) and write the gamed variants.

    uv run python scripts/03_normalise.py [--raw data/raw/biasbusters] [--catalog data/derived/catalog_empty.json]

The rules are in src/clickmodels/normalise.py (module docstring). Every description is re-derived from
the source fields of its ToolBench endpoint, so the input catalog only fixes which tools there are.

Not committed (data/derived/, holds the source's text):
  data/derived/<catalog>_norm.json   the catalog with normalised descriptions (names, schemas unchanged)
  data/derived/gamed_<schemas>.json  {tool id: gamed description} for every near-miss (E2's adversarial ranker)
Committed (counts only):
  data/normalise_report.json         word lengths before and after, per family and role, and SHA-256s
"""

import argparse
import dataclasses
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from clickmodels import biasbusters as bb  # noqa: E402
from clickmodels import normalise as nm  # noqa: E402
from clickmodels.lists import Catalog, load_catalog, save_catalog  # noqa: E402


def lengths(words: list[int]) -> dict:
    a = np.asarray(words)
    return {"n": int(a.size), "min": int(a.min()), "median": float(np.median(a)),
            "max": int(a.max()), "sd": round(float(a.std()), 2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/raw/biasbusters")
    ap.add_argument("--catalog", default="data/derived/catalog_empty.json")
    ap.add_argument("--report", default="data/normalise_report.json")
    args = ap.parse_args()
    src = Path(args.catalog)

    eps = {e["id"]: e for e in bb.endpoints(bb.load_raw(args.raw)["metadata"])}
    catalog = load_catalog(src)
    before = {t.id: t.description for t in catalog.tools.values()}
    after = {}
    for t in catalog.tools.values():
        e = eps[t.id]
        after[t.id] = nm.normalise(e["api_desc"], e["api"], e["tool"], e["tool_desc"])
    tools = [dataclasses.replace(t, description=after[t.id]) for t in catalog.tools.values()]
    normed = Catalog(tools, list(catalog.queries.values()))
    out = src.with_name(src.stem + "_norm.json")
    shas = {"input": bb.sha256_file(src), str(out): save_catalog(normed, out)}

    gamed = {t.id: nm.gamed(after[t.id]) for t in tools if t.family.startswith("near:")}
    schemas = src.stem.split("_", 1)[1] if "_" in src.stem else src.stem
    gpath = src.with_name(f"gamed_{schemas}.json")
    raw = (json.dumps(gamed, indent=1, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")
    gpath.write_bytes(raw)
    shas[str(gpath)] = hashlib.sha256(raw).hexdigest()

    groups = {}
    for t in tools:
        role = ("capable" if not t.family.startswith(("near:", "filler")) else
                "near-miss" if t.family.startswith("near:") else "far")
        fam = t.family.split(":")[-1] if role != "far" else "all"
        groups.setdefault(f"{fam}/{role}", []).append(t.id)
    by_group = {g: {"before": lengths([len(before[i].split()) for i in ids]),
                    "after": lengths([len(after[i].split()) for i in ids])}
                for g, ids in sorted(groups.items())}
    gap = {}
    for g, v in by_group.items():
        fam, role = g.split("/")
        if role == "capable" and f"{fam}/near-miss" in by_group:
            gap[fam] = {k: round(v[k]["median"] - by_group[f"{fam}/near-miss"][k]["median"], 1)
                        for k in ("before", "after")}
    report = {
        "rules": "src/clickmodels/normalise.py (module docstring)",
        "word_cap": nm.WORD_CAP,
        "promo_lexicon_size": len(nm.PROMO),
        "tools": len(tools),
        "changed": sum(before[i] != after[i] for i in after),
        "at_or_over_cap_before": sum(len(before[i].split()) >= nm.WORD_CAP for i in after),
        "cut_with_ellipsis": sum(after[i].endswith("...") and not before[i].endswith("...")
                                 for i in after),
        "words_by_family_and_role": by_group,
        "capable_minus_near_miss_median_words": gap,
        "gamed": len(gamed),
        "sha256": shas,
    }
    Path(args.report).write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("tools", "changed", "capable_minus_near_miss_median_words",
                                              "gamed", "sha256")}, indent=1))


if __name__ == "__main__":
    main()

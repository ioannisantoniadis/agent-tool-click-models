"""Build the BiasBusters/ToolBench catalog: families, near-misses, far distractors and the split.

    uv run python scripts/02_catalog.py [--raw data/raw/biasbusters] [--schemas empty|source]

Committed (ids, scores and checksums only; the source has no license):
  data/near_misses.json   near-misses per family (id, TF-IDF cosine) and the far-distractor ids
  data/splits.json        families and queries per experiment
Not committed (data/derived/, holds the source's text):
  data/derived/catalog_<schemas>.json   tools with descriptions and schemas, and queries
  data/derived/handcheck.csv            the E0 and E1 families' near-misses, for the hand check
"""

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from clickmodels import biasbusters as bb  # noqa: E402
from clickmodels.lists import save_catalog  # noqa: E402

# E0 takes one family (all 100 of its queries, PREREGISTRATION.md E0), E1 two; the rest are kept
# unseen for E2 and E3, whose split is fixed before E2.
SPLIT = {"E0": 1, "E1": 2, "reserved": 7}


def dump(obj, path) -> str:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(obj, indent=1, ensure_ascii=False) + "\n").encode("utf-8")
    path.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/raw/biasbusters")
    ap.add_argument("--schemas", default="empty", choices=["empty", "source"])
    ap.add_argument("--out", default="data")
    ap.add_argument("--handcheck", default="data/handcheck_labels.csv",
                    help="the author's hand-check labels; 'yes' and 'unsure' near-misses are excluded "
                         "('' for none)")
    args = ap.parse_args()
    out = Path(args.out)

    raw = bb.load_raw(args.raw)
    eps = bb.endpoints(raw["metadata"])
    members = bb.cluster_members(raw)
    stats = {}
    exclude = bb.handcheck_exclusions(args.handcheck) if args.handcheck else {}
    near = bb.mine_near_misses(eps, members, stats=stats, exclude=exclude)
    fill = bb.filler(eps, members)
    catalog = bb.build_catalog(raw, near, fill, schemas=args.schemas)
    split = bb.split_families(members, SPLIT)

    shas = {}
    shas["near_misses.json"] = dump({
        "source": {"repo": bb.REPO, "commit": bb.COMMIT},
        "rule": "src/clickmodels/biasbusters.py (module docstring), N_NEAR=%d" % bb.N_NEAR,
        "capable": members,
        "capable_if": {f: bb.CAPABLE_IF[f] for f in near},
        "dropped_by_pattern": stats,
        "excluded_by_handcheck": {f: sorted(ids) for f, ids in sorted(exclude.items())},
        "near_misses": near,
        "far": fill,
    }, out / "near_misses.json")
    shas["splits.json"] = dump({
        "unit": "family (BiasBusters cluster); every query of a family goes to one experiment",
        "families": split,
        "queries": {exp: sorted(q.id for q in catalog.queries.values() if q.family in fams)
                    for exp, fams in split.items()},
    }, out / "splits.json")
    shas[f"derived/catalog_{args.schemas}.json"] = save_catalog(
        catalog, out / "derived" / f"catalog_{args.schemas}.json")

    by_id = {e["id"]: e for e in eps}
    path = out / "derived" / "handcheck.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["experiment", "family", "rank", "cosine", "near_miss_id", "near_miss_text",
                    "capable_example_id", "capable_example_text", "example_query",
                    "can_answer_the_family_queries (yes/no/unsure)"])
        for exp in ("E0", "E1"):
            for fam in (f for f in split[exp] if f in near):
                cap = by_id[members[fam][0]]
                q0 = next(q.text for q in catalog.queries.values() if q.family == fam)
                for rank, (i, s) in enumerate(near[fam], 1):
                    w.writerow([exp, fam, rank, s, i, bb.endpoint_text(by_id[i]), cap["id"],
                                bb.endpoint_text(cap), q0, ""])
    shas["derived/handcheck.csv"] = bb.sha256_file(path)

    print(json.dumps({"tools": len(catalog.tools), "queries": len(catalog.queries),
                      "families": split, "mined": sorted(near), "dropped_by_pattern": stats,
                      "sha256": shas}, indent=1))


if __name__ == "__main__":
    main()

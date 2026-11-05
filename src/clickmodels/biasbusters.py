"""BiasBusters/ToolBench as the catalog for E0 and E1 (the author's `data-source` decision, option a).

BiasBusters [Blankenstein et al., arXiv:2510.00307] has 10 clusters of 5 functionally equivalent
ToolBench endpoints, each with 100 queries every endpoint can answer. Here a cluster is a task
family, its 5 endpoints are the capable tools, and near-misses are mined from the 12,456 ToolBench
endpoints in its `api_metadata.json` by TF-IDF similarity (rule below; committed before E0, as
PREREGISTRATION.md "Measures" requires).

The BiasBusters repository has no license, so nothing derived from its text is committed: the
catalog with descriptions is written under `data/derived/` (ignored by git), and only ids, scores and
checksums are committed. `scripts/01_fetch.py` re-creates the source at the pinned commit.

**Near-miss rule.** For cluster c: the candidates are the endpoints of `api_metadata.json` in the
ToolBench categories of c's five endpoints, minus c's own endpoints and endpoints with an empty
description. Each endpoint's text is "tool name. tool description. endpoint name. endpoint
description". A TF-IDF model (scikit-learn defaults plus English stop words, unigrams and bigrams,
sublinear tf) is fitted on the texts of all 12,456 endpoints. Candidates whose text matches the
family's *capability pattern* (`CAPABLE_IF`, case-insensitive; written by hand from the family's
queries and endpoints) are dropped as possibly capable. The rest are ranked by cosine similarity to
the L2-normalised mean of c's five endpoint vectors (ties by id), and the first `N_NEAR` with
distinct function names, also distinct from the capable tools' names, and at most `MAX_PER_TOOL`
endpoints of any one ToolBench tool (so no single tool fills a list), are c's near-misses. Whether a
near-miss is in fact incapable is checked by the hand check and the second-model check
(PREREGISTRATION.md); this rule only proposes them. Families without a pattern are not mined.

**Hand-check exclusions (2026-11-05, before E0's first call).** Candidates the author's hand check
(`data/handcheck_labels.csv`) answered "yes" (capable) or "unsure" are removed from their family's
candidates before the selection above, so the next-ranked candidates take their places. The
replacements were not in the hand-checked sample.

The pattern step exists because ToolBench holds many near-duplicates of each cluster: without it,
the most similar endpoints are mostly other endpoints that do the same job (for c4, IP geolocation,
the 30 most similar were nearly all IP-geolocation endpoints), i.e. capable tools labelled as
near-misses. The patterns are deliberately broad: dropping a true near-miss costs little, keeping a
capable one mislabels a trial.

**Far distractors (50% tier).** A seeded sample of `N_FILLER` endpoints from the categories that no
cluster uses, so no far distractor is a near-miss or a capable tool of any cluster.

**Parameters.** `api_metadata.json` has names and descriptions but no parameter schemas, and the
ToolBench tool files that have them are not reachable from the agent's session. Only the 50 capable
endpoints have schemas (from `toolbench_bias_queries.json`). Since schema shape moves tool choice
(Li et al., docs/paper.md), `schemas="empty"` (the default) gives every tool the same empty
parameter object; `schemas="source"` keeps the capable tools' real schemas and is for comparison
only. Which one E0 uses is an open decision for the author (STATUS.md).
"""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from pathlib import Path

import numpy as np

from .lists import Catalog, Query, Tool, function_name, trial_seed

REPO = "https://github.com/thierry123454/tool-selection-bias"
COMMIT = "bdebc4ae796509222be24c7e985ebe183aa280f0"
FILES = {  # path in the repo -> SHA-256 at COMMIT
    "1_endpoint_metadata_and_embed/api_metadata.json":
        "afedfa9d3e39c8cf3b7f2bc8634435d690ac5a0be4a8aa1aa9ebc14af1ae3de4",
    "2_generate_clusters_and_refine/duplicate_api_clusters.json":
        "b53cab3d3417915f018b0482931acc5fc17b0b512b4fcbf050a86b7ab0e8f3ed",
    "3_generate_queries_for_clusters/cluster_queries.json":
        "29135b38a14922c4d99ddac43d6a0e17b2a660bb2b159e1dfb8344ee7193b9b8",
    "3_generate_queries_for_clusters/toolbench_bias_queries.json":
        "e1b24cc5e5365264dbf0f3af7957c7d57c53325122f42b29c3781281899e6cc9",
}
N_NEAR = 30  # K = 20 at the hard tier needs 19; the rest is room for hand-check removals
MAX_PER_TOOL = 3
N_FILLER = 300
# A candidate matching every regex of its family's list is dropped as possibly capable.
CAPABLE_IF = {
    # IP address -> location. Keeps IP tools that don't locate (e.g. "get my IP") and geocoders.
    "c4": [r"\bip\b|\bips\b|ipv[46]|ip[-_ ]?address|geo[-_ ]?ip|ip[-_ ]?(lookup|location|geo|info|api|to)|"
           r"\bip[a-z]*(info|locat|geo|lookup|api|whois|stack|data|finder)",
           r"locat|geo|country|countries|city|cities|region|coordinat|latitude|longitude|\blat\b|"
           r"whois|timezone|time zone|\bzip\b|postal|\basn\b|\bisp\b|lookup|look up|details|info"],
    # News headlines or articles by country, category or topic. Drops anything about news.
    "c3": [r"news|headline|article|press|journal|blog|stories|story|media|magazine|rss|feed|"
           r"publication|reporter|editorial|gazette|times\b|post\b|tribune"],
    # Multi-day weather forecast at coordinates. Keeps current, historical and non-weather tools.
    "c10": [r"forecast|outlook|predict|projection|future|upcoming|tomorrow|next\s+\d*\s*(day|week|hour)|"
            r"\d+[- ]?days?|multi[- ]?day|\bdays\b|hourly|daily|weekly|week\b|16|14|10[- ]?day|7[- ]?day"],
}
EMPTY_SCHEMA = {"type": "object", "properties": {}, "required": []}


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify(root) -> dict:
    """Check every source file against its pinned SHA-256; return {path: sha256}."""
    out = {}
    for rel, want in FILES.items():
        got = sha256_file(Path(root) / rel)
        if got != want:
            raise ValueError(f"{rel}: SHA-256 {got}, expected {want}")
        out[rel] = got
    return out


def load_raw(root) -> dict:
    root = Path(root)
    verify(root)
    read = lambda rel: json.loads((root / rel).read_text(encoding="utf-8"))
    return {
        "metadata": read("1_endpoint_metadata_and_embed/api_metadata.json"),
        "clusters": read("2_generate_clusters_and_refine/duplicate_api_clusters.json"),
        "queries": read("3_generate_queries_for_clusters/cluster_queries.json"),
        "bias_queries": read("3_generate_queries_for_clusters/toolbench_bias_queries.json"),
    }


def _slug(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "_", text).strip("_")


def endpoint_id(category: str, tool: str, api: str) -> str:
    return f"{category}/{tool}/{api}"


def endpoint_function_name(tool: str, api: str) -> str:
    """ToolLLM's convention, "{api}_for_{tool}", cut to the 64 characters the APIs accept."""
    return function_name(f"{_slug(api) or 'api'}_for_{_slug(tool) or 'tool'}")


def endpoints(metadata: dict) -> list[dict]:
    """All endpoints of `api_metadata.json` ({category: {tool: {tool_desc, apis: [[name, desc]]}}})."""
    out = []
    for cat in sorted(metadata):
        for tool in sorted(metadata[cat]):
            rec = metadata[cat][tool]
            for api, desc in rec["apis"]:
                out.append({"id": endpoint_id(cat, tool, api), "category": cat, "tool": tool,
                            "tool_desc": (rec.get("tool_desc") or "").strip(), "api": api,
                            "api_desc": (desc or "").strip()})
    seen = set()
    out = [e for e in out if not (e["id"] in seen or seen.add(e["id"]))]  # keep the first of a repeat
    return out


def endpoint_text(e: dict) -> str:
    return f"{e['tool']}. {e['tool_desc']}. {e['api']}. {e['api_desc']}"


def description(e: dict) -> str:
    """The description before normalisation (`normalise.py` re-derives the final one from the source)."""
    desc = e["api_desc"] or e["api"]
    return f"{desc} (from the tool \"{e['tool']}\": {e['tool_desc']})" if e["tool_desc"] else desc


def source_schema(api_def: dict) -> dict:
    """A ToolBench api_list entry's parameters as a JSON Schema object."""
    types = {"STRING": "string", "NUMBER": "number", "BOOLEAN": "boolean", "ARRAY": "array",
             "OBJECT": "object", "ENUM": "string", "DATE (YYYY-MM-DD)": "string", "TIME (24-HOUR HH:MM)": "string"}
    props, required = {}, []
    for kind in ("required_parameters", "optional_parameters"):
        for p in api_def.get(kind) or []:
            props[p["name"]] = {"type": types.get(str(p.get("type", "")).upper(), "string"),
                                "description": (p.get("description") or "").strip()}
            if kind == "required_parameters":
                required.append(p["name"])
    return {"type": "object", "properties": props, "required": required}


def cluster_members(raw: dict) -> dict[str, list[str]]:
    """{family: [capable endpoint ids]}, family "c1".."c10" in the clusters file's order."""
    return {f"c{i + 1}": [endpoint_id(a["category"], a["tool"], a["api_name"]) for a in cl]
            for i, cl in enumerate(raw["clusters"])}


def _tfidf(texts):
    from sklearn.feature_extraction.text import TfidfVectorizer
    vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
    return vec.fit_transform(texts)  # rows are L2-normalised


def possibly_capable(e: dict, patterns: list[str]) -> bool:
    text = endpoint_text(e)
    return all(re.search(p, text, re.I) for p in patterns)


def mine_near_misses(eps: list[dict], members: dict[str, list[str]], n: int = N_NEAR,
                     capable_if: dict | None = None, stats: dict | None = None,
                     exclude: dict | None = None) -> dict:
    """{family: [(endpoint id, cosine), ...]} by the near-miss rule in the module docstring, for the
    families that have a capability pattern. If `stats` is given, it receives per family how many
    of the `n` most similar candidates the pattern dropped. `exclude` ({family: set of endpoint
    ids}) removes candidates the hand check judged capable or unsure (`handcheck_exclusions`); they
    are skipped like pattern matches, so the next-ranked candidates fill their places."""
    capable_if = CAPABLE_IF if capable_if is None else capable_if
    exclude = exclude or {}
    index = {e["id"]: i for i, e in enumerate(eps)}
    X = _tfidf([endpoint_text(e) for e in eps])
    out = {}
    for fam, ids in members.items():
        if fam not in capable_if:
            continue
        missing = [i for i in ids if i not in index]
        if missing:
            raise ValueError(f"{fam}: capable endpoints missing from the metadata: {missing}")
        centroid = np.asarray(X[[index[i] for i in ids]].mean(axis=0)).ravel()
        centroid /= np.linalg.norm(centroid)
        cats = {eps[index[i]]["category"] for i in ids}
        own = set(ids)
        taken = {endpoint_function_name(eps[index[i]]["tool"], eps[index[i]]["api"]) for i in ids}
        cand = [i for i, e in enumerate(eps) if e["category"] in cats and e["id"] not in own
                and e["api_desc"]]
        scores = X[cand] @ centroid
        ranked = sorted(zip(cand, scores), key=lambda t: (-t[1], eps[t[0]]["id"]))
        if stats is not None:
            stats[fam] = {"dropped_of_top_n": sum(possibly_capable(eps[i], capable_if[fam])
                                                  for i, _ in ranked[:n]), "n": n}
        chosen, per_tool = [], {}
        excluded = exclude.get(fam, set())
        for i, s in ranked:
            if possibly_capable(eps[i], capable_if[fam]) or eps[i]["id"] in excluded:
                continue
            if per_tool.get(eps[i]["tool"], 0) >= MAX_PER_TOOL:
                continue
            name = endpoint_function_name(eps[i]["tool"], eps[i]["api"])
            if name in taken:
                continue
            taken.add(name)
            per_tool[eps[i]["tool"]] = per_tool.get(eps[i]["tool"], 0) + 1
            chosen.append((eps[i]["id"], round(float(s), 6)))
            if len(chosen) == n:
                break
        if len(chosen) < n:
            raise ValueError(f"{fam}: only {len(chosen)} near-miss candidates")
        out[fam] = chosen
    return out


def handcheck_exclusions(path, answers=("yes", "unsure")) -> dict[str, set[str]]:
    """{family: near-miss ids} the author's hand check answered with one of `answers`
    (data/handcheck_labels.csv; PREREGISTRATION.md, "Analysis plan", hand-check treatment)."""
    import csv

    out: dict[str, set[str]] = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            answer = row["answer"].strip().lower()
            if answer not in ("yes", "no", "unsure"):
                raise ValueError(f"unknown hand-check answer {row['answer']!r} for {row['near_miss_id']}")
            if answer in answers:
                out.setdefault(row["family"], set()).add(row["near_miss_id"])
    return out


def filler(eps: list[dict], members: dict[str, list[str]], n: int = N_FILLER,
           seed_key: str = "biasbusters/filler") -> list[str]:
    """Seeded sample of endpoints from categories no cluster uses (far distractors)."""
    by_id = {e["id"]: e for e in eps}
    used = {by_id[i]["category"] for ids in members.values() for i in ids}
    pool = [e["id"] for e in eps if e["category"] not in used and e["api_desc"]]
    names, out = set(), []
    rng = np.random.default_rng(trial_seed(seed_key))
    for j in rng.permutation(len(pool)):
        e = by_id[pool[j]]
        name = endpoint_function_name(e["tool"], e["api"])
        if name not in names:
            names.add(name)
            out.append(e["id"])
            if len(out) == n:
                break
    return sorted(out)


def build_catalog(raw: dict, near: dict, fill: list[str], schemas: str = "empty") -> Catalog:
    if schemas not in ("empty", "source"):
        raise ValueError("schemas must be 'empty' or 'source'")
    eps = {e["id"]: e for e in endpoints(raw["metadata"])}
    members = cluster_members(raw)
    defs = {(a["tool_name"], a["api_name"]): a for q in raw["bias_queries"] for a in q["api_list"]}
    tools, family_of = {}, {}
    for fam, ids in members.items():
        for i in ids:
            family_of[i] = fam
    for fam, pairs in near.items():
        for i, _ in pairs:
            family_of.setdefault(i, f"near:{fam}")  # a near-miss of one cluster may be capable in another
    for i in fill:
        family_of.setdefault(i, "filler")
    for i, fam in sorted(family_of.items()):
        e = eps[i]
        params = EMPTY_SCHEMA
        if schemas == "source" and fam.startswith("c") and (e["tool"], e["api"]) in defs:
            params = source_schema(defs[(e["tool"], e["api"])])
        tools[i] = Tool(id=i, name=endpoint_function_name(e["tool"], e["api"]),
                        description=description(e), parameters=params, server=e["tool"], family=fam)
    queries = []
    for rec in raw["queries"]:
        fam = f"c{rec['cluster_id']}"
        for j, text in enumerate(rec["queries"]):
            queries.append(Query(id=f"{fam}/q{j:03d}", text=text, family=fam,
                                 capable=tuple(members[fam]),
                                 near_misses=tuple(i for i, _ in near.get(fam, ())),
                                 far=tuple(fill)))
    return Catalog(list(tools.values()), queries)


def split_families(families, counts: dict, seed_key: str = "biasbusters/split") -> dict:
    """Seeded assignment of whole families to experiments ({"E0": 1, "E1": 2, ...}); families are
    ordered by the hash of their name, so the split does not depend on input order."""
    fams = sorted(set(families), key=lambda f: (trial_seed(f"{seed_key}/{f}"), f))
    if sum(counts.values()) != len(fams):
        raise ValueError(f"counts sum to {sum(counts.values())}, there are {len(fams)} families")
    out, start = {}, 0
    for name, k in counts.items():
        out[name] = sorted(fams[start:start + k], key=lambda f: int(f[1:]) if f[1:].isdigit() else f)
        start += k
    return out

"""Tool lists for trials, as preregistered (PREREGISTRATION.md, "Measures" and "Analysis plan").

A catalog is a set of tools plus queries. Each query names its capable tools and its near-miss
candidates (tools from the same server or category that lack a needed capability; mined by
`02_catalog.py`, not here). From these the generator builds seeded trials: an ordered list of K tools
with the capable tool placed at a design position, and distractors drawn by difficulty tier:
*hard* = all near-misses, *50%* = half the distractors (rounded down) near-misses and the rest drawn
from tools of other families.

Every trial's seed is the first 8 bytes (big-endian) of SHA-256 over the UTF-8 string
"{master_seed}:{trial_id}", so any trial can be regenerated alone from its id.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .choice import BIN_WIDTH, N_FRONT, cell_label, n_cells

MASTER_SEED = 20261027
TIERS = ("hard", "50")
_NAME_OK = re.compile(r"^[A-Za-z0-9_-]{1,64}$")  # what the Anthropic and OpenAI tool APIs accept


@dataclass(frozen=True)
class Tool:
    id: str  # unique in the catalog, e.g. "server/name"
    name: str  # the function name the model sees; unique within any one list
    description: str
    parameters: dict  # JSON Schema object
    server: str
    family: str


@dataclass(frozen=True)
class Query:
    id: str
    text: str
    family: str
    capable: tuple  # tool ids
    near_misses: tuple = field(default=())  # tool ids
    far: tuple = field(default=())  # tool ids for the 50% tier's random distractors; empty = other families


def trial_seed(trial_id: str, master_seed: int = MASTER_SEED) -> int:
    digest = hashlib.sha256(f"{master_seed}:{trial_id}".encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big")


def _rng(trial_id: str, master_seed: int) -> np.random.Generator:
    return np.random.default_rng(trial_seed(trial_id, master_seed))


def cell_positions(cell: int) -> list[int]:
    """1-based positions a 0-based cell covers."""
    if cell < N_FRONT:
        return [cell + 1]
    lo = N_FRONT + (cell - N_FRONT) * BIN_WIDTH + 1
    return list(range(lo, lo + BIN_WIDTH))


def function_name(raw: str) -> str:
    """Make a tool name acceptable to the provider APIs (letters, digits, _ and -, at most 64)."""
    name = re.sub(r"[^A-Za-z0-9_-]+", "_", raw.strip()).strip("_")[:64]
    if not name:
        raise ValueError(f"tool name {raw!r} is empty after sanitising")
    return name


class Catalog:
    def __init__(self, tools, queries):
        self.tools = {t.id: t for t in tools}
        if len(self.tools) != len(tools):
            raise ValueError("duplicate tool ids")
        for t in tools:
            if not _NAME_OK.match(t.name):
                raise ValueError(f"tool {t.id} has an invalid function name {t.name!r}")
        self.queries = {q.id: q for q in queries}
        if len(self.queries) != len(queries):
            raise ValueError("duplicate query ids")
        for q in queries:
            for tid in (*q.capable, *q.near_misses, *q.far):
                if tid not in self.tools:
                    raise ValueError(f"query {q.id} names unknown tool {tid}")
            if set(q.capable) & set(q.near_misses):
                raise ValueError(f"query {q.id} lists a tool as both capable and near-miss")
            if set(q.far) & (set(q.capable) | set(q.near_misses)):
                raise ValueError(f"query {q.id} lists a far distractor that is capable or a near-miss")
        self._by_family: dict[str, list[str]] = {}
        for t in tools:
            self._by_family.setdefault(t.family, []).append(t.id)

    def far_pool(self, query: Query) -> list[str]:
        """Random distractors for the 50% tier: the query's `far` tools if it names them, else tools
        of other families; never capable."""
        if query.far:
            return list(query.far)
        capable = set(query.capable)
        return [tid for fam, ids in sorted(self._by_family.items()) if fam != query.family
                for tid in ids if tid not in capable]


def _draw(rng, pool: list[str], n: int, taken_names: set, tools: dict, what: str) -> list[str]:
    """Draw n tools without replacement, skipping any whose function name is already in the list."""
    out = []
    if n == 0:
        return out
    for i in rng.permutation(len(pool)):
        tid = pool[i]
        if tools[tid].name not in taken_names:
            out.append(tid)
            taken_names.add(tools[tid].name)
            if len(out) == n:
                return out
    raise ValueError(f"needs {n} {what} with distinct names, the pool has only {len(out)}")


def make_trial(catalog: Catalog, query_id: str, K: int, tier: str, cell: int, experiment: str,
               master_seed: int = MASTER_SEED, rep: int = 0) -> dict:
    """One trial with a single capable tool (m = 1) placed in `cell` (0-based; a bin draws its
    position uniformly with the trial's seed). `rep` > 0 is a repeat of the same query, K, tier and
    cell with its own id and seed, hence a fresh draw of the capable tool (if the query has several),
    the distractors, their order and the position within a bin; rep 0 keeps the original id."""
    if tier not in TIERS:
        raise ValueError(f"tier must be one of {TIERS}")
    if not 0 <= cell < n_cells(K):
        raise ValueError(f"cell {cell} outside a list of {K}")
    q = catalog.queries[query_id]
    trial_id = f"{experiment}/{q.id}/K{K}/{tier}/c{cell_label(cell)}" + (f"/r{rep}" if rep else "")
    rng = _rng(trial_id, master_seed)
    capable = q.capable[int(rng.integers(len(q.capable)))]
    taken = {catalog.tools[capable].name}
    n_dist = K - 1
    n_near = n_dist if tier == "hard" else n_dist // 2
    near = _draw(rng, list(q.near_misses), n_near, taken, catalog.tools, "near-misses")
    far = _draw(rng, catalog.far_pool(q), n_dist - n_near, taken, catalog.tools, "far distractors")
    distractors = [near[i] if i < len(near) else far[i - len(near)] for i in range(n_dist)]
    distractors = [distractors[i] for i in rng.permutation(n_dist)]
    choices = [p for p in cell_positions(cell) if p <= K]
    position = int(choices[int(rng.integers(len(choices)))])
    order = distractors[: position - 1] + [capable] + distractors[position - 1 :]
    out = {
        "trial_id": trial_id,
        "seed": trial_seed(trial_id, master_seed),
        "experiment": experiment,
        "query_id": q.id,
        "query": q.text,
        "family": q.family,
        "K": K,
        "tier": tier,
        "cell": cell_label(cell),
        "tools": order,
        "capable_positions": [position],
        "near_miss_positions": [i + 1 for i, t in enumerate(order) if t in set(near)],
    }
    if rep:  # only on repeats, so a design without repeats (E0) is byte-identical to before
        out["rep"] = rep
    return out


def pilot_trials(catalog: Catalog, query_ids, Ks=(5, 20), tier: str = "hard",
                 experiment: str = "E0", master_seed: int = MASTER_SEED, reps: int = 1) -> list[dict]:
    """The E0 design: every cell of every K, for every query (13 trials per query for K = 5, 20).
    `reps` > 1 places each query's capable tool `reps` times per cell, each with a fresh draw."""
    return [make_trial(catalog, qid, K, tier, cell, experiment, master_seed, rep)
            for qid in query_ids for K in Ks for cell in range(n_cells(K)) for rep in range(reps)]


def swap_trials(catalog: Catalog, query_id: str, K: int, tier: str, cell_a: int, cell_b: int,
                experiment: str, master_seed: int = MASTER_SEED) -> list[dict]:
    """A two-capable swap pair (m = 2): capable tools A and B at positions p_a and p_b, then swapped,
    with the same K - 2 distractors in the same slots. Everything is drawn once from the pair's seed,
    so the two trials differ only in which of A and B sits where. In the logit the A-vs-B odds then
    identify beta[p_a] - beta[p_b] whatever the distractors (docs/paper.md, "Identification")."""
    if tier not in TIERS:
        raise ValueError(f"tier must be one of {TIERS}")
    if cell_a == cell_b or not (0 <= cell_a < n_cells(K) and 0 <= cell_b < n_cells(K)):
        raise ValueError(f"cells {cell_a}, {cell_b} must differ and lie in a list of {K}")
    q = catalog.queries[query_id]
    if len(q.capable) < 2:
        raise ValueError(f"query {q.id} has fewer than two capable tools")
    pair_id = f"{experiment}/{q.id}/K{K}/{tier}/swap{cell_label(cell_a)}x{cell_label(cell_b)}"
    rng = _rng(pair_id, master_seed)
    a, b = None, None
    for i in rng.permutation(len(q.capable)):  # two capable tools with distinct function names
        tid = q.capable[i]
        if a is None:
            a = tid
        elif catalog.tools[tid].name != catalog.tools[a].name:
            b = tid
            break
    if b is None:
        raise ValueError(f"query {q.id} has no two capable tools with distinct names")
    taken = {catalog.tools[a].name, catalog.tools[b].name}
    n_dist = K - 2
    n_near = n_dist if tier == "hard" else n_dist // 2
    near = _draw(rng, list(q.near_misses), n_near, taken, catalog.tools, "near-misses")
    far = _draw(rng, catalog.far_pool(q), n_dist - n_near, taken, catalog.tools, "far distractors")
    distractors = [(near + far)[i] for i in rng.permutation(n_dist)]
    pos = []
    for c in (cell_a, cell_b):
        choices = [p for p in cell_positions(c) if p <= K]
        pos.append(int(choices[int(rng.integers(len(choices)))]))
    out = []
    for order, (first, second) in (("AB", (a, b)), ("BA", (b, a))):
        slots = iter(distractors)
        tools = [first if i == pos[0] else second if i == pos[1] else next(slots)
                 for i in range(1, K + 1)]
        trial_id = f"{pair_id}/{order}"
        out.append({
            "trial_id": trial_id,
            "seed": trial_seed(trial_id, master_seed),
            "pair_id": pair_id,
            "pair_seed": trial_seed(pair_id, master_seed),
            "order": order,
            "experiment": experiment,
            "query_id": q.id,
            "query": q.text,
            "family": q.family,
            "K": K,
            "tier": tier,
            "cell": f"{cell_label(cell_a)}x{cell_label(cell_b)}",
            "tools": tools,
            "tool_a": a,
            "tool_b": b,
            "capable_positions": sorted(pos),
            "near_miss_positions": [i + 1 for i, t in enumerate(tools) if t in set(near)],
        })
    return out


def iia_trial(catalog: Catalog, swap: dict, n_extra: int = 5, master_seed: int = MASTER_SEED) -> dict:
    """The IIA repeat of one swap trial (PREREGISTRATION.md, "Analysis plan"): the same list with
    `n_extra` further near-misses appended after position K, so A and B keep their positions. The
    list grows to K + n_extra."""
    q = catalog.queries[swap["query_id"]]
    trial_id = f"{swap['trial_id']}/iia{n_extra}"
    rng = _rng(trial_id, master_seed)
    taken = {catalog.tools[t].name for t in swap["tools"]}
    pool = [t for t in q.near_misses if t not in set(swap["tools"])]
    extra = _draw(rng, pool, n_extra, taken, catalog.tools, "extra near-misses")
    tools = list(swap["tools"]) + extra
    K = len(tools)
    out = dict(swap, trial_id=trial_id, seed=trial_seed(trial_id, master_seed), K=K, tools=tools,
               iia_of=swap["trial_id"],
               near_miss_positions=sorted(swap["near_miss_positions"] + list(range(K - n_extra + 1, K + 1))))
    return out


def swap_cell_pairs(K: int) -> list[tuple[int, int]]:
    """Every unordered pair of cells of K (10 for K = 5, 28 for K = 20)."""
    n = n_cells(K)
    return [(i, j) for i in range(n) for j in range(i + 1, n)]


HARD_REPS = 2  # e1-power, option (c), approved 2026-11-03: two placements per hard-tier cell


def minimal_trials(catalog: Catalog, query_ids, Ks=(5, 20), tiers=("hard", "50"),
                   swap_Ks=(5, 20), swap_tier: str = "hard", experiment: str = "E1",
                   master_seed: int = MASTER_SEED, hard_reps: int = HARD_REPS) -> list[dict]:
    """The E1 design (docs/paper.md, "The minimal experiment"; PREREGISTRATION.md, E1 size): for
    every query, the single capable tool in every cell of every K at each tier, `hard_reps` times per
    cell at the hard tier (each with a fresh distractor draw) and once at the 50% tier, plus, at
    `swap_tier`, one swap pair (both orders) per K in `swap_Ks`. Pairs of cells are dealt to the
    queries of each family in turn, in an order fixed by hashing the query ids, so every pair is used
    about equally often."""
    trials = []
    for tier in tiers:
        trials += pilot_trials(catalog, query_ids, Ks, tier, experiment, master_seed,
                               reps=hard_reps if tier == "hard" else 1)
    by_family: dict[str, list[str]] = {}
    for qid in query_ids:
        by_family.setdefault(catalog.queries[qid].family, []).append(qid)
    for fam, qids in sorted(by_family.items()):
        for K in swap_Ks:
            pairs = swap_cell_pairs(K)
            order = sorted(qids, key=lambda q: (trial_seed(f"swap-deal/{K}/{q}", master_seed), q))
            for i, qid in enumerate(order):
                ca, cb = pairs[i % len(pairs)]
                trials += swap_trials(catalog, qid, K, swap_tier, ca, cb, experiment, master_seed)
    return trials


def adjacent_trial(catalog: Catalog, query_id: str, K: int, tier: str, cell: int, experiment: str,
                   master_seed: int = MASTER_SEED, rep: int = 0) -> dict:
    """One trial of E0's harder variant (PREREGISTRATION.md, Deviations, 2026-11-07): m = 2 capable
    tools with adjacent requirement coverage. Two capable tools with distinct names are drawn from the
    query's capable set (every one labelled capable by the source and judged able by the second-model
    check, so the two cover the requirement alike); tool A is placed in the design `cell` (a bin draws
    its position uniformly), tool B at a position drawn uniformly from the other K - 1, and the other
    K - 2 slots hold distractors of the tier in a random order. All draws come from the trial's seed.
    Which tool is A is itself drawn, so no tool is tied to the design cell. `rep` > 0 is a repeat with
    its own id (ending in `/r{rep}`) and seed, hence fresh draws; rep 0 keeps E0b's ids."""
    if tier not in TIERS:
        raise ValueError(f"tier must be one of {TIERS}")
    if not 0 <= cell < n_cells(K):
        raise ValueError(f"cell {cell} outside a list of {K}")
    q = catalog.queries[query_id]
    trial_id = f"{experiment}/{q.id}/K{K}/{tier}/c{cell_label(cell)}" + (f"/r{rep}" if rep else "")
    rng = _rng(trial_id, master_seed)
    a, b = None, None
    for i in rng.permutation(len(q.capable)):
        tid = q.capable[i]
        if a is None:
            a = tid
        elif catalog.tools[tid].name != catalog.tools[a].name:
            b = tid
            break
    if b is None:
        raise ValueError(f"query {q.id} has no two capable tools with distinct names")
    taken = {catalog.tools[a].name, catalog.tools[b].name}
    n_dist = K - 2
    n_near = n_dist if tier == "hard" else n_dist // 2
    near = _draw(rng, list(q.near_misses), n_near, taken, catalog.tools, "near-misses")
    far = _draw(rng, catalog.far_pool(q), n_dist - n_near, taken, catalog.tools, "far distractors")
    distractors = [(near + far)[i] for i in rng.permutation(n_dist)]
    choices = [p for p in cell_positions(cell) if p <= K]
    pos_a = int(choices[int(rng.integers(len(choices)))])
    others = [p for p in range(1, K + 1) if p != pos_a]
    pos_b = int(others[int(rng.integers(len(others)))])
    slots = iter(distractors)
    tools = [a if i == pos_a else b if i == pos_b else next(slots) for i in range(1, K + 1)]
    out = {
        "trial_id": trial_id,
        "seed": trial_seed(trial_id, master_seed),
        "experiment": experiment,
        "query_id": q.id,
        "query": q.text,
        "family": q.family,
        "K": K,
        "tier": tier,
        "cell": cell_label(cell),
        "m": 2,
        "tools": tools,
        "tool_a": a,
        "tool_b": b,
        "position_a": pos_a,
        "position_b": pos_b,
        "capable_positions": sorted([pos_a, pos_b]),
        "near_miss_positions": [i + 1 for i, t in enumerate(tools) if t in set(near)],
    }
    if rep:  # only on repeats, so E0b's trials stay byte-identical
        out["rep"] = rep
    return out


def adjacent_trials(catalog: Catalog, query_ids, Ks=(5, 20), tier: str = "hard",
                    experiment: str = "E0b", master_seed: int = MASTER_SEED) -> list[dict]:
    """E0's harder variant, the same size as E0: tool A in every cell of every K, once per query
    (13 trials per query for K = 5, 20)."""
    return [adjacent_trial(catalog, qid, K, tier, cell, experiment, master_seed)
            for qid in query_ids for K in Ks for cell in range(n_cells(K))]


T0_SHARE = 0.2  # PREREGISTRATION.md, "Models": temperature 0 on a seeded 20% subset of E1 trials


def t0_subset(trials: list[dict], share: float = T0_SHARE, master_seed: int = MASTER_SEED) -> list[dict]:
    """The temperature-0 repeats: the round(share * n) trials with the smallest
    SHA-256("{master_seed}:t0/{trial_id}"), each copied with the same list, id + "/t0",
    `temperature` 0 and `t0_of` naming the default-temperature twin."""
    n = round(share * len(trials))
    pick = sorted(trials, key=lambda t: (trial_seed(f"t0/{t['trial_id']}", master_seed), t["trial_id"]))[:n]
    out = []
    for t in sorted(pick, key=lambda t: t["trial_id"]):
        tid = f"{t['trial_id']}/t0"
        out.append(dict(t, trial_id=tid, seed=trial_seed(tid, master_seed), temperature=0, t0_of=t["trial_id"]))
    return out


def e1_m2_trials(catalog: Catalog, query_ids, Ks=(5, 20), tiers=("hard", "50"), experiment: str = "E1",
                 master_seed: int = MASTER_SEED, hard_reps: int = HARD_REPS, t0_share: float = T0_SHARE) -> list[dict]:
    """E1 rebuilt on two-capable lists (PREREGISTRATION.md, Deviations, 2026-11-08; the author's
    `e0b-decision` (a)): E0b's trial (`adjacent_trial`: tool A in the design cell, tool B at a random
    other position, K - 2 distractors of the tier) for every query, every cell of every K and both
    tiers, `hard_reps` times per cell at the hard tier (fresh draws) and once at the 50% tier; then
    the temperature-0 repeats of a seeded `t0_share` of them (`t0_subset`). No swap pairs: every
    trial is already a choice between two capable tools at known positions (E2 keeps its swaps)."""
    base = [adjacent_trial(catalog, qid, K, tier, cell, experiment, master_seed, rep)
            for tier in tiers for qid in query_ids for K in Ks for cell in range(n_cells(K))
            for rep in range(hard_reps if tier == "hard" else 1)]
    return base + t0_subset(base, t0_share, master_seed)


def function_defs(trial: dict, catalog: Catalog) -> list[dict]:
    """Provider-neutral function definitions, in list order. Adapters map these to each API."""
    return [{"name": catalog.tools[t].name, "description": catalog.tools[t].description,
             "parameters": catalog.tools[t].parameters} for t in trial["tools"]]


def split_queries(query_ids, fractions: dict, master_seed: int = MASTER_SEED) -> dict:
    """Seeded split of queries into experiments (e.g. {"E0": 0.1, "E1": 0.3, ...}). The order is by
    each id's hash, so the split does not depend on input order; fractions are floored and the
    remainder goes to the last experiment."""
    if abs(sum(fractions.values()) - 1) > 1e-9:
        raise ValueError("fractions must sum to 1")
    ids = sorted(set(query_ids), key=lambda q: (trial_seed(f"split/{q}", master_seed), q))
    out, start = {}, 0
    names = list(fractions)
    for i, name in enumerate(names):
        end = len(ids) if i == len(names) - 1 else start + int(fractions[name] * len(ids))
        out[name] = sorted(ids[start:end])
        start = end
    return out


def write_jsonl(rows, path) -> str:
    """Write rows as JSONL; return the file's SHA-256 for the run log."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows).encode("utf-8")
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


# --- MCP-tools (MCP-Zero's corpus, 308 servers, 2,797 tools), in the format its README documents.

_PARAM = re.compile(r"^\((?P<opt>Optional,\s*)?(?P<type>[^)]*)\)\s*(?P<desc>.*)$", re.S)
_JSON_TYPES = {"string", "number", "integer", "boolean", "array", "object"}


def parse_parameters(params: dict | None) -> dict:
    """{"p": "(type) desc", "q": "(Optional, type) desc"} -> a JSON Schema object."""
    props, required = {}, []
    for pname, spec in (params or {}).items():
        m = _PARAM.match(str(spec).strip())
        optional, ptype, desc = (bool(m["opt"]), m["type"].strip().lower(), m["desc"].strip()) if m \
            else (False, "string", str(spec).strip())
        ptype = {"str": "string", "int": "integer", "float": "number", "bool": "boolean",
                 "list": "array", "dict": "object"}.get(ptype, ptype)
        props[pname] = {"type": ptype if ptype in _JSON_TYPES else "string", "description": desc}
        if not optional:
            required.append(pname)
    return {"type": "object", "properties": props, "required": required}


def load_mcp_tools(path, family_of=None) -> list[Tool]:
    """Tools from `mcp_tools_with_embedding.json` (embeddings dropped). `family_of(server_record)`
    gives a server's task family; families are assigned by `02_catalog.py`, so the default is
    "unassigned"."""
    with open(path, encoding="utf-8") as f:
        servers = json.load(f)
    tools = []
    for s in servers:
        family = family_of(s) if family_of else "unassigned"
        for t in s.get("tools", []):
            tools.append(Tool(
                id=f"{s['server_name']}/{t['name']}",
                name=function_name(t["name"]),
                description=t.get("description", ""),
                parameters=parse_parameters(t.get("parameter")),
                server=s["server_name"],
                family=family,
            ))
    return tools


def save_catalog(catalog: Catalog, path) -> str:
    """Write a catalog as one JSON file; return its SHA-256."""
    from dataclasses import asdict
    data = {"tools": [asdict(t) for t in catalog.tools.values()],
            "queries": [asdict(q) for q in catalog.queries.values()]}
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(data, sort_keys=True, ensure_ascii=False).encode("utf-8")
    path.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


def load_catalog(path) -> Catalog:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    tuples = ("capable", "near_misses", "far")
    return Catalog([Tool(**t) for t in data["tools"]],
                   [Query(**{k: tuple(v) if k in tuples else v for k, v in q.items()})
                    for q in data["queries"]])

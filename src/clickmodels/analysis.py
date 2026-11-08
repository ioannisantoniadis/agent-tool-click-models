"""The preregistered analyses of E0 and E1 (PREREGISTRATION.md, "Decision thresholds").

Input is the parsed trial records `scripts/06_parse.py` writes (one row per trial: model, family,
K, tier, cell, kind, capable_positions, outcome, chosen_position, correct, query_id). Nothing here
calls a model. Every threshold is a constant below, copied from the preregistration.

E0: per model and K, per-cell accuracy, shuffled-list accuracy, the position curve with query-
bootstrap intervals, flatness and spread; then the decision (proceed / stop branch / author decides).
Both also report the held-out log-likelihood comparison of the position logit with the
relevance-only, PBM and cascade models (`compare.py`; H1's secondary measure, which decides nothing)
and the robustness refit with query random intercepts on u (`mixed.py`; point estimates, decides nothing).
E1: H1 (transfer of the curve across two families, by MAE) and H1b (spread at the hard tier minus the
50% tier, K = 5).

Made exact here and in the preregistration before E0 (see its E0 and H1 sections):
- E0 stop branch, per model: every cell at both K has accuracy >= 0.95, or at *each* K the spread is
  < 0.2 and the curve is flat.
- H1 observed share at position p: among single-capable trials with the capable tool at p whose
  outcome is a chosen listed tool, the share choosing it (the conditional logit predicts the choice
  given that a listed tool is chosen; no call, refusal and invalid are left out, as in the fit).
"""

from __future__ import annotations

import hashlib
import json
from typing import Callable

import numpy as np
import pandas as pd

from . import choice, compare, mixed
from .lists import MASTER_SEED

ACC_WINDOW = (0.3, 0.9)  # shuffled-list accuracy window (E0 proceed, H1 step 2)
CEILING = 0.95  # E0 stop branch: accuracy at or above this in every cell
SPREAD_MIN = 0.2  # E0 stop branch: spread below this (log-odds)
MAE_MAX = 0.05  # H1 step 2
B_DEFAULT = 2000  # bootstrap resamples, PREREGISTRATION.md "Intervals"
# Identification guard (PREREGISTRATION.md, Deviations, 2026-11-07): a curve is "not identified" when
# it has fewer than this many position-informative choices per free beta (n_cells - 1).
MIN_INFORMATIVE_PER_BETA = 5
# E0b decision (PREREGISTRATION.md, Deviations, 2026-11-07)
E0B_ALPHA = 0.05 / 6  # likelihood-ratio test of beta = 0, per model and K (0.05 over 2 K x 3 models)
E0B_EQUIV = (0.40, 0.60)  # stop-type needs the earlier-tool share's interval inside this band
E0_MODELS = ("haiku-5.5", "sonnet-5.5", "qwen3.5-9b")  # open model: STATUS.md `open-model` (a)
# E1 on two-capable lists (PREREGISTRATION.md, Deviations, 2026-11-08; the author's `e0b-decision` (a),
# cheap first): Haiku 5.5 and Qwen3.5-9B only. Sonnet waits for a separate request after E1.
E1_MODELS = ("haiku-5.5", "qwen3.5-9b")
# likelihood-ratio test of beta = 0 per model, K and tier: 0.05 over every test that can decide H1
# (2 models x 2 K x 2 tiers, since the 50% tier is used when the hard tier has no positional K) = 0.00625
H1_ALPHA = 0.05 / (2 * 2 * len(E1_MODELS))


def analysis_seed(*parts) -> int:
    """Fixed bootstrap seed per analysis: the first 8 bytes of SHA-256(master seed, parts)."""
    key = "/".join([str(MASTER_SEED), *map(str, parts)]).encode()
    return int.from_bytes(hashlib.sha256(key).digest()[:8], "big")


def in_window(acc: float | None) -> bool:
    return acc is not None and ACC_WINDOW[0] <= acc <= ACC_WINDOW[1]


# ---------------------------------------------------------------- data


def single_trials(df: pd.DataFrame) -> pd.DataFrame:
    """Single-capable trials that were not missing (the denominator of accuracy)."""
    return df[(df["kind"] == "single") & (df["outcome"] != "missing")]


def cell_accuracy(d: pd.DataFrame, K: int) -> dict:
    """0-based cell -> accuracy over the non-missing single trials of one K (all outcomes count;
    only a chosen capable tool is correct). Cells with no trials are absent."""
    acc = d.groupby("cell")["correct"].mean()
    labels = [choice.cell_label(c) for c in range(choice.n_cells(K))]
    return {c: float(acc[lab]) for c, lab in enumerate(labels) if lab in acc.index}


def shuffled_accuracy(d: pd.DataFrame, K: int) -> float | None:
    cells = cell_accuracy(d, K)
    return choice.shuffled_accuracy(cells, K) if len(cells) == choice.n_cells(K) else None


def choice_data(d: pd.DataFrame, group_col: str | None = None) -> choice.ChoiceData:
    """The trials of `d` whose outcome is a chosen listed tool, for the conditional logit."""
    chosen = d[d["outcome"] == "chosen"]
    chosen = chosen.assign(group="all" if group_col is None else chosen[group_col].astype(str))
    return choice.ChoiceData.from_frame(chosen)


def observed_shares(d: pd.DataFrame) -> dict:
    """1-based position (1..5) -> share choosing the capable tool, among chosen-outcome trials with
    the capable tool at that position."""
    chosen = d[d["outcome"] == "chosen"]
    pos = chosen["capable_positions"].map(lambda c: c[0])
    hit = chosen["chosen_position"].to_numpy() == pos.to_numpy()
    out = pd.Series(hit, index=pos.to_numpy()).groupby(level=0).mean()
    return {p: float(out[p]) for p in range(1, choice.N_FRONT + 1) if p in out.index}


def outcome_counts(d: pd.DataFrame) -> dict:
    return {k: int(v) for k, v in d["outcome"].value_counts().sort_index().items()}


# ---------------------------------------------------------------- bootstrap


def joint_bootstrap(datas: list[choice.ChoiceData], stat: Callable[[list[choice.Fit]], np.ndarray],
                    B: int, seed: int, ridge: float = 0.0):
    """Query-clustered percentile bootstrap over one or more datasets that share queries: each
    resample draws queries (with replacement) from the union and takes all their trials in every
    dataset. `stat(fits)` gets one fit per dataset. Returns (estimate, lo, hi, n_not_converged)."""
    est = np.asarray(stat([choice.fit(d, ridge=ridge) for d in datas]), float)
    queries = np.unique(np.concatenate([d.query for d in datas]))
    index = {q: i for i, q in enumerate(queries)}
    rows_of = []
    for d in datas:
        inv = np.array([index[q] for q in d.query], dtype=int)
        order = np.argsort(inv, kind="stable")
        bounds = np.searchsorted(inv[order], np.arange(len(queries) + 1))
        rows_of.append([order[bounds[i]:bounds[i + 1]] for i in range(len(queries))])
    rng = np.random.default_rng(seed)
    draws, not_converged = [], 0
    for _ in range(B):
        pick = rng.integers(0, len(queries), len(queries))
        fits = []
        for d, rows in zip(datas, rows_of):
            f = choice.fit(d.subset(np.concatenate([rows[q] for q in pick])), ridge=ridge)
            not_converged += not f.converged
            fits.append(f)
        draws.append(np.asarray(stat(fits), float))
    draws = np.array(draws)
    return est, np.percentile(draws, 2.5, axis=0), np.percentile(draws, 97.5, axis=0), not_converged


def informative_choices(data: choice.ChoiceData) -> int:
    """Chosen-outcome trials that carry information about position: a choice of a tool that is not
    capable, or any choice in a list with two or more capable tools (a choice between equally capable
    tools). When every choice is of the single capable tool, the likelihood is maximised as u grows
    without bound whatever beta is, so beta is not identified (E0: 0 such choices in 3,900 trials)."""
    wrong = ~data.capable[np.arange(len(data.chosen)), data.chosen]
    multi = data.capable.sum(axis=1) >= 2
    return int(np.sum(wrong | multi))


def identification(data: choice.ChoiceData) -> dict:
    """The identification guard (PREREGISTRATION.md, Deviations, 2026-11-07)."""
    n = informative_choices(data)
    need = MIN_INFORMATIVE_PER_BETA * (data.n_cells - 1)
    return {"n_informative": n, "min_informative": need, "identified": n >= need}


def curve_with_intervals(data: choice.ChoiceData, B: int, seed: int) -> dict:
    """beta (all cells) and the spread over 1..5, each with a 95% query-bootstrap interval, and the
    preregistered flatness verdict. Under the identification guard a curve that is not identified is
    never non-flat (`non_flat_unguarded` keeps the rule's raw verdict, for the record)."""
    est, lo, hi, nc = joint_bootstrap([data], lambda f: np.append(f[0].beta, choice.spread(f[0].beta)), B, seed)
    labels = [choice.cell_label(c) for c in range(data.n_cells)]
    beta, blo, bhi = est[:-1], lo[:-1], hi[:-1]
    ident = identification(data)
    raw = choice.non_flat(blo, bhi)
    return {**ident, "beta": dict(zip(labels, beta.round(4).tolist())),
            "beta_lo": dict(zip(labels, blo.round(4).tolist())),
            "beta_hi": dict(zip(labels, bhi.round(4).tolist())),
            "spread": round(float(est[-1]), 4), "spread_lo": round(float(lo[-1]), 4),
            "spread_hi": round(float(hi[-1]), 4), "non_flat": bool(raw and ident["identified"]),
            "non_flat_unguarded": raw, "n_chosen": int(data.chosen.size), "bootstrap_not_converged": nc}


def family_beta_difference(da: choice.ChoiceData, db: choice.ChoiceData, B: int, seed: int) -> dict:
    """beta fitted on family A minus beta fitted on family B, per cell, with a 95% percentile
    bootstrap interval that resamples queries within each family (the families share no queries).
    Reported beside H1's MAE, which is insensitive to steepness at high accuracy (PREREGISTRATION.md,
    H1, e1-power note); descriptive, decides nothing."""
    def rows_by_query(d):
        qs, inv = np.unique(d.query, return_inverse=True)
        return [np.flatnonzero(inv == i) for i in range(len(qs))]

    fa, fb = choice.fit(da), choice.fit(db)
    est = fa.beta - fb.beta
    ra, rb = rows_by_query(da), rows_by_query(db)
    rng = np.random.default_rng(seed)
    draws, nc = [], 0
    for _ in range(B):
        fits = []
        for d, rows in ((da, ra), (db, rb)):
            pick = rng.integers(0, len(rows), len(rows))
            f = choice.fit(d.subset(np.concatenate([rows[q] for q in pick])))
            nc += not f.converged
            fits.append(f)
        draws.append(fits[0].beta - fits[1].beta)
    draws = np.array(draws)
    lo, hi = np.percentile(draws, 2.5, axis=0), np.percentile(draws, 97.5, axis=0)
    labels = [choice.cell_label(c) for c in range(da.n_cells)]
    return {"diff": dict(zip(labels, est.round(4).tolist())),
            "diff_lo": dict(zip(labels, lo.round(4).tolist())),
            "diff_hi": dict(zip(labels, hi.round(4).tolist())),
            "spread_diff": round(float(choice.spread(fa.beta) - choice.spread(fb.beta)), 4),
            "bootstrap_not_converged": nc}


def model_comparison(data: choice.ChoiceData) -> dict:
    """Held-out log-likelihood comparison; a data problem (e.g. too few chosen trials) is reported,
    not raised, since this measure decides nothing."""
    try:
        return compare.heldout_comparison(data)
    except ValueError as e:
        return {"error": str(e)}


def random_intercept(data: choice.ChoiceData) -> dict:
    """The preregistered robustness fit (query random intercepts on u); reported, decides nothing.
    A data problem is reported, not raised."""
    try:
        return mixed.robustness(data)
    except ValueError as e:
        return {"error": str(e)}


# ---------------------------------------------------------------- E0


def e0_model(df: pd.DataFrame, model: str, B: int = B_DEFAULT) -> dict:
    """All E0 quantities for one model (its parsed rows, one family, hard tier)."""
    out = {"model": model, "outcomes": outcome_counts(df), "by_K": {}}
    single = single_trials(df)
    for K, d in single.groupby("K"):
        K = int(K)
        cells = cell_accuracy(d, K)
        data = choice_data(d)
        curve = curve_with_intervals(data, B, analysis_seed("E0", model, K))
        acc = shuffled_accuracy(d, K)
        out["by_K"][K] = {
            "n_trials": int(len(d)), "outcomes": outcome_counts(d),
            "cell_accuracy": {choice.cell_label(c): round(a, 4) for c, a in cells.items()},
            "shuffled_accuracy": None if acc is None else round(acc, 4),
            "in_window": in_window(acc),
            "ceiling": len(cells) == choice.n_cells(K) and min(cells.values()) >= CEILING,
            **curve,
            "model_comparison": model_comparison(data),
            "random_intercept": random_intercept(data),
        }
    return out


def e0_classify(m: dict) -> dict:
    """Stop-type and proceed verdicts for one model's `e0_model` output."""
    ks = m["by_K"].values()
    ceiling = bool(ks) and all(k["ceiling"] for k in ks)
    # guard (Deviations, 2026-11-07): a curve that is not identified is neither non-flat nor flat
    flat_small = bool(ks) and all(k.get("identified", True) and k["spread"] < SPREAD_MIN
                                  and not k["non_flat"] for k in ks)
    proceed_K = [K for K, k in m["by_K"].items() if k["in_window"] and k["non_flat"]]
    return {"stop_type": ceiling or flat_small, "ceiling_all_cells": ceiling,
            "flat_and_small_at_every_K": flat_small, "proceed_at_K": proceed_K}


def e0_decision(models: dict, expected=E0_MODELS) -> dict:
    """`models` maps model key -> `e0_model` output. Returns the preregistered E0 decision:
    proceed, stop_branch (run the m = 2 variant under its own gate) or author_decides; or
    incomplete when a preregistered model is missing."""
    cls = {k: e0_classify(m) for k, m in models.items()}
    missing = [k for k in expected if k not in models]
    proceed = [k for k, c in cls.items() if c["proceed_at_K"]]
    if missing:
        decision = "incomplete"
    elif proceed:
        decision = "proceed"
    elif all(c["stop_type"] for c in cls.values()):
        decision = "stop_branch"
    else:
        decision = "author_decides"
    # the two branches exclude each other by construction (a proceed model is in the window and non-flat)
    assert not (proceed and all(c["stop_type"] for c in cls.values()))
    return {"decision": decision, "missing_models": missing, "proceed_models": proceed,
            "per_model": cls}


# ---------------------------------------------------------------- E0b: E0's harder variant (m = 2)


def position_lrt(data: choice.ChoiceData) -> dict:
    """Likelihood-ratio test of the position logit against relevance-only (every beta = 0), one
    joint test with n_cells - 1 degrees of freedom."""
    from scipy.stats import chi2

    full = choice.fit(data)
    null = choice.fit(data, fixed_beta=np.zeros(data.n_cells))
    stat = max(0.0, 2 * (full.loglik - null.loglik))
    df = data.n_cells - 1
    return {"lr_stat": round(stat, 4), "df": df, "p": float(chi2.sf(stat, df))}


def capable_split(d: pd.DataFrame, B: int, seed: int) -> dict:
    """Among chosen-outcome trials whose chosen tool is capable: the share choosing the capable tool
    at the earlier position, with a 95% query-bootstrap interval (part of the E0b decision), and,
    descriptive, the share choosing tool A by A's cell."""
    ch = d[(d["outcome"] == "chosen") & d["correct"].astype(bool)]
    if ch.empty:
        return {"n": 0, "earlier_share": None, "earlier_share_lo": None, "earlier_share_hi": None,
                "a_share_by_cell": {}}
    earlier = (ch["chosen_position"].to_numpy() == ch["capable_positions"].map(min).to_numpy()).astype(float)
    qs, inv = np.unique(ch["query_id"].to_numpy(), return_inverse=True)
    hits, counts = np.bincount(inv, weights=earlier), np.bincount(inv)
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(B):
        pick = rng.integers(0, len(qs), len(qs))
        draws.append(hits[pick].sum() / counts[pick].sum())
    a_hit = pd.Series(ch["chosen_position"].to_numpy() == ch["position_a"].to_numpy(), index=ch["cell"].to_numpy())
    by_cell = a_hit.groupby(level=0).mean()
    return {"n": int(len(ch)), "earlier_share": round(float(earlier.mean()), 4),
            "earlier_share_lo": round(float(np.percentile(draws, 2.5)), 4),
            "earlier_share_hi": round(float(np.percentile(draws, 97.5)), 4),
            "a_share_by_cell": {str(k): round(float(v), 4) for k, v in by_cell.items()}}


def e0b_model(df: pd.DataFrame, model: str, B: int = B_DEFAULT) -> dict:
    """All E0b quantities for one model: per K, outcome counts, accuracy (a capable tool chosen),
    the position curve with intervals under the identification guard, and the descriptive split
    between the two capable tools."""
    out = {"model": model, "outcomes": outcome_counts(df), "by_K": {}}
    m2 = df[(df["kind"] == "m2") & (df["outcome"] != "missing")]
    for K, d in m2.groupby("K"):
        K = int(K)
        base = {"n_trials": int(len(d)), "outcomes": outcome_counts(d),
                "accuracy": round(float(d["correct"].mean()), 4)}
        if not (d["outcome"] == "chosen").any():  # nothing to fit: not identified
            out["by_K"][K] = {**base, "n_informative": 0, "identified": False, "non_flat": False,
                              "spread": None, "position_lrt": None,
                              "capable_split": capable_split(d, B, 0)}
            continue
        data = choice_data(d)
        out["by_K"][K] = {
            **base,
            **curve_with_intervals(data, B, analysis_seed("E0b", model, K)),
            "position_lrt": position_lrt(data),
            "capable_split": capable_split(d, B, analysis_seed("E0b-earlier", model, K)),
            "model_comparison": model_comparison(data),
            "random_intercept": random_intercept(data),
        }
    return out


def e0b_classify(m: dict, Ks=(5, 20)) -> dict:
    """Per model (Deviations, 2026-11-07). Position found at K: the curve is identified, the
    likelihood-ratio test of beta = 0 has p < 0.05/6 and the spread is >= 0.2. Stop-type: at each K
    the curve is identified, the test has p >= 0.05/6 and the earlier-tool share's 95% interval lies
    inside [0.40, 0.60]. Levels chosen on synthetic agents before any call
    (`scripts/14_e0b_decision_check.py`). (E0's ceiling branch does not apply, since with two capable tools either
    choice is correct; E0's per-beta flatness rule and spread are still reported, but decide nothing
    here: in simulation at this size they misjudge a flat agent too often.)"""
    ks = [m["by_K"].get(K) for K in Ks]

    def equivalent(k):
        cs = k["capable_split"]
        return cs["n"] > 0 and E0B_EQUIV[0] <= cs["earlier_share_lo"] and cs["earlier_share_hi"] <= E0B_EQUIV[1]

    stop = all(k is not None and k["identified"] and k["position_lrt"]["p"] >= E0B_ALPHA and equivalent(k)
               for k in ks)
    found = [K for K, k in zip(Ks, ks) if k is not None and k["identified"]
             and k["position_lrt"]["p"] < E0B_ALPHA and k["spread"] >= SPREAD_MIN]
    return {"stop_type": stop, "position_found_at_K": found}


def e0b_decision(models: dict, expected=E0_MODELS) -> dict:
    """stop (all three models stop-type: write the short negative paper, as preregistered),
    position_found (at least one model has position found at some K: the author decides how E1
    goes on), author_decides otherwise, or incomplete. No further spend
    follows from any of them without a new gate."""
    cls = {k: e0b_classify(m) for k, m in models.items()}
    missing = [k for k in expected if k not in models]
    found = [k for k, c in cls.items() if c["position_found_at_K"]]
    if missing:
        decision = "incomplete"
    elif all(c["stop_type"] for c in cls.values()):
        decision = "stop"
    elif found:
        decision = "position_found"
    else:
        decision = "author_decides"
    assert not (found and all(c["stop_type"] for c in cls.values()))
    return {"decision": decision, "missing_models": missing, "position_found_models": found,
            "per_model": cls}


# ---------------------------------------------------------------- E1: H1 and H1b


def h1_cell(d: pd.DataFrame, families: tuple[str, str], K: int, tier: str, model: str, B: int) -> dict:
    """H1 steps 1-2 for one model at one K and tier. `d` holds the non-missing single trials of that
    K and tier for both families."""
    a, b = families
    da, db = d[d["family"] == a], d[d["family"] == b]
    acc = {a: shuffled_accuracy(da, K), b: shuffled_accuracy(db, K)}
    maes = {}
    for src, dst, dsrc, ddst in ((a, b, da, db), (b, a, db, da)):
        maes[f"{src}->{dst}"] = choice.transfer_mae(choice.fit(choice_data(dsrc)), choice_data(ddst),
                                                   observed_shares(ddst), K)
    mae = float(np.mean(list(maes.values())))
    pooled_data = choice_data(d, "family")
    pooled = curve_with_intervals(pooled_data, B, analysis_seed("E1-H1", model, K, tier))
    # descriptive, does not decide H1: beta_A - beta_B per cell (MAE is blind to steepness near ceiling)
    beta_diff = family_beta_difference(choice_data(da), choice_data(db), B,
                                       analysis_seed("E1-H1-betadiff", model, K, tier))
    passes = all(in_window(x) for x in acc.values()) and mae <= MAE_MAX and pooled["non_flat"]
    return {"shuffled_accuracy": {f: None if x is None else round(x, 4) for f, x in acc.items()},
            "in_window_both": all(in_window(x) for x in acc.values()),
            "mae_by_direction": {k: round(v, 4) for k, v in maes.items()},
            "mae": round(mae, 4), "pooled": pooled, "passes": bool(passes),
            "family_beta_difference": {"families": f"{a}-{b}", **beta_diff},
            # secondary, does not decide H1: held-out log-likelihood of the four models
            "model_comparison": model_comparison(pooled_data),
            # robustness, does not decide H1: query random intercepts on u (u per family)
            "random_intercept": random_intercept(pooled_data)}


def h1_support(cells: dict, Ks=(5, 20)) -> dict:
    """H1 step 3. `cells` maps (K, tier) -> `h1_cell` output."""
    for tier in ("hard", "50"):
        window = [K for K in Ks if (K, tier) in cells and cells[(K, tier)]["in_window_both"]]
        if window:
            ok = all(cells[(K, tier)]["passes"] for K in window)
            return {"tier_used": tier, "K_in_window": window, "supports": ok, "testable": True}
    return {"tier_used": None, "K_in_window": [], "supports": False, "testable": False}


def h1b_model(d: pd.DataFrame, model: str, B: int, K: int = 5) -> dict:
    """H1b for one model: delta = spread(hard) - spread(50%) on K = 5, each from the pooled-family
    fit, with a joint query-bootstrap interval (the same queries appear in both tiers)."""
    d = d[d["K"] == K]
    hard = choice_data(d[d["tier"] == "hard"], "family")
    fifty = choice_data(d[d["tier"] == "50"], "family")
    stat = lambda f: np.array([choice.spread(f[0].beta) - choice.spread(f[1].beta),  # noqa: E731
                               choice.spread(f[0].beta), choice.spread(f[1].beta)])
    est, lo, hi, nc = joint_bootstrap([hard, fifty], stat, B, analysis_seed("E1-H1b", model, K))
    return {"delta": round(float(est[0]), 4), "delta_lo": round(float(lo[0]), 4),
            "delta_hi": round(float(hi[0]), 4), "spread_hard": round(float(est[1]), 4),
            "spread_50": round(float(est[2]), 4), "supports": bool(est[0] > 0 and lo[0] > 0),
            "bootstrap_not_converged": nc}


def e1_model(df: pd.DataFrame, model: str, families: tuple[str, str], B: int = B_DEFAULT) -> dict:
    single = single_trials(df)
    cells = {}
    for (K, tier), d in single.groupby(["K", "tier"]):
        cells[(int(K), str(tier))] = h1_cell(d, families, int(K), str(tier), model, B)
    return {"model": model, "outcomes": outcome_counts(df),
            "h1_cells": {f"K{K}/{t}": c for (K, t), c in sorted(cells.items())},
            "h1": h1_support(cells), "h1b": h1b_model(single, model, B)}


def e1_decision(models: dict, expected=E1_MODELS) -> dict:
    """H1 holds if at least half the models support it; H1b holds if most (strictly more than half)
    support it and is refuted if most do not."""
    missing = [k for k in expected if k not in models]
    n = len(models)
    h1_yes = [k for k, m in models.items() if m["h1"]["supports"]]
    h1b_yes = [k for k, m in models.items() if m["h1b"]["supports"]]
    h1b_no = [k for k, m in models.items() if not m["h1b"]["supports"]]
    return {"missing_models": missing,
            "H1": "incomplete" if missing else ("holds" if 2 * len(h1_yes) >= n else "refuted"),
            "H1_supporting": h1_yes,
            "H1b": "incomplete" if missing else ("holds" if 2 * len(h1b_yes) > n
                                                 else "refuted" if 2 * len(h1b_no) > n else "undecided"),
            "H1b_supporting": h1b_yes}


# ---------------------------------------------------------------- E1 on two-capable lists (m = 2)
# PREREGISTRATION.md, Deviations, 2026-11-08: H1 and H1b restated on E0b-style lists, before any E1
# call. The single-capable functions above (h1_cell, h1_support, e1_model, e1_decision) are the
# superseded design's and are kept for the record; `scripts/11_transfer.py` uses the ones below.


def e1_primary(df: pd.DataFrame) -> pd.DataFrame:
    """E1's primary data: non-missing two-capable trials at the provider's default temperature."""
    temp = df["temperature"] if "temperature" in df else pd.Series(None, index=df.index, dtype=object)
    return df[(df["kind"] == "m2") & (df["outcome"] != "missing") & temp.isna()]


def a_share_transfer(beta: np.ndarray, d: pd.DataFrame) -> dict:
    """H1 step 1 on m = 2 lists, one direction: with beta fixed (the other family's estimate, or all
    zero for the flat baseline), fit only u on `d` (one family's trials of one K and tier), then for
    each position p = 1..5 compare the predicted and the observed share choosing tool A, over the
    chosen-outcome trials with A at p. The prediction is each trial's logit probability of A given its
    own list (B's position varies by trial), averaged. Returns the MAE and the per-position shares."""
    ch = d[d["outcome"] == "chosen"]
    data = choice_data(d)
    beta = np.asarray(beta, float)[: data.n_cells]
    f = choice.fit(data, fixed_beta=beta)
    v = choice._utilities(data, beta, np.array([f.u["all"]]))
    prob = np.exp(v - v.max(axis=1, keepdims=True))
    prob /= prob.sum(axis=1, keepdims=True)
    pa = ch["position_a"].to_numpy(int)
    pred = prob[np.arange(len(pa)), pa - 1]
    obs = (ch["chosen_position"].to_numpy(int) == pa).astype(float)
    shares = {}
    for p in range(1, choice.N_FRONT + 1):
        at = pa == p
        if not at.any():
            raise ValueError(f"no chosen trial with tool A at position {p}")
        shares[p] = (float(pred[at].mean()), float(obs[at].mean()))
    mae = float(np.mean([abs(a - b) for a, b in shares.values()]))
    return {"mae": mae, "u": float(f.u["all"]),
            "predicted": {p: round(a, 4) for p, (a, _) in shares.items()},
            "observed": {p: round(b, 4) for p, (_, b) in shares.items()}}


def h1m2_core(d: pd.DataFrame, families: tuple[str, str], K: int) -> dict:
    """The deciding part of the restated H1 steps 1-2 (no bootstrap): the two-direction transfer
    MAE of tool A's share and the flat baseline's, the identification guard and the likelihood-ratio
    test on the pooled-family fit. The curve is *positional* if identified with p < H1_ALPHA; the
    model *passes* if positional, MAE <= 0.05 and MAE below the flat baseline's (beta = 0, u refitted
    the same way)."""
    a, b = families
    da, db = d[d["family"] == a], d[d["family"] == b]
    trans, flat = {}, {}
    for src, dst, dsrc, ddst in ((a, b, da, db), (b, a, db, da)):
        trans[f"{src}->{dst}"] = a_share_transfer(choice.fit(choice_data(dsrc)).beta, ddst)
        flat[f"{src}->{dst}"] = a_share_transfer(np.zeros(choice.n_cells(K)), ddst)
    mae = float(np.mean([t["mae"] for t in trans.values()]))
    mae_flat = float(np.mean([t["mae"] for t in flat.values()]))
    pooled_data = choice_data(d, "family")
    ident = identification(pooled_data)
    lrt = position_lrt(pooled_data)
    positional = bool(ident["identified"] and lrt["p"] < H1_ALPHA)
    return {"transfer": {k: {**v, "mae": round(v["mae"], 4), "u": round(v["u"], 4)} for k, v in trans.items()},
            "mae": round(mae, 4), "mae_flat": round(mae_flat, 4), **ident,
            "position_lrt": lrt, "positional": positional,
            "passes": bool(positional and mae <= MAE_MAX and mae < mae_flat),
            "beats_flat": bool(positional and mae < mae_flat)}


def h1m2_cell(d: pd.DataFrame, families: tuple[str, str], K: int, tier: str, model: str, B: int) -> dict:
    """Restated H1 steps 1-2 for one model at one K and tier (`h1m2_core`), with the reported
    extras: accuracy per family, the pooled curve with intervals, the earlier-tool share, the
    per-family beta difference, the held-out comparison and the random-intercept refit. `d` is
    `e1_primary` rows of that K and tier for both families."""
    a, b = families
    da, db = d[d["family"] == a], d[d["family"] == b]
    pooled_data = choice_data(d, "family")
    pooled = curve_with_intervals(pooled_data, B, analysis_seed("E1m2-H1", model, K, tier))
    beta_diff = family_beta_difference(choice_data(da), choice_data(db), B,
                                       analysis_seed("E1m2-H1-betadiff", model, K, tier))
    return {"accuracy": {f: round(float(x["correct"].mean()), 4) for f, x in ((a, da), (b, db))},
            "outcomes": outcome_counts(d), **h1m2_core(d, families, K), "pooled": pooled,
            "capable_split": capable_split(d, B, analysis_seed("E1m2-earlier", model, K, tier)),
            "family_beta_difference": {"families": f"{a}-{b}", **beta_diff},
            "model_comparison": model_comparison(pooled_data),
            "random_intercept": random_intercept(pooled_data)}


def h1m2_support(cells: dict, Ks=(5, 20)) -> dict:
    """Restated H1 step 3. A K is testable at a tier if its curve is positional there. A model
    supports H1 if it passes at every testable K of the hard tier and at least one K is testable;
    if none is, the 50% tier is used the same way; with none at either tier it is untestable and
    does not support."""
    for tier in ("hard", "50"):
        testable = [K for K in Ks if (K, tier) in cells and cells[(K, tier)]["positional"]]
        if testable:
            return {"tier_used": tier, "K_testable": testable, "testable": True,
                    "supports": all(cells[(K, tier)]["passes"] for K in testable)}
    return {"tier_used": None, "K_testable": [], "testable": False, "supports": False}


def t0_secondary(df: pd.DataFrame) -> dict:
    """The preregistered temperature-0 secondary analysis, descriptive: per K and tier, the
    temperature-0 repeats' outcomes, earlier-tool share and likelihood-ratio test, and how often a
    repeat chose the same position as its default-temperature twin."""
    t0 = df[(df["kind"] == "m2") & df.get("temperature", pd.Series(None, index=df.index)).notna()
            & (df["outcome"] != "missing")]
    twin = df.set_index("trial_id")
    out = {}
    for (K, tier), d in t0.groupby(["K", "tier"]):
        ch = d[(d["outcome"] == "chosen") & d["correct"].astype(bool)]
        tw = twin.loc[d["t0_of"]]
        both = (d["outcome"].to_numpy() == "chosen") & (tw["outcome"].to_numpy() == "chosen")
        same = d["chosen_position"].to_numpy()[both] == tw["chosen_position"].to_numpy()[both]
        earlier = (ch["chosen_position"].to_numpy() == ch["capable_positions"].map(min).to_numpy())
        tw_ch = tw[(tw["outcome"] == "chosen") & tw["correct"].astype(bool)]
        tw_earlier = tw_ch["chosen_position"].to_numpy() == tw_ch["capable_positions"].map(min).to_numpy()
        res = {"n": int(len(d)), "outcomes": outcome_counts(d),
               "earlier_share": round(float(earlier.mean()), 4) if len(ch) else None,
               "twin_earlier_share": round(float(tw_earlier.mean()), 4) if len(tw_ch) else None,
               "same_choice_as_twin": round(float(same.mean()), 4) if both.any() else None,
               "n_both_chosen": int(both.sum())}
        if (d["outcome"] == "chosen").any():
            data = choice_data(d)
            res.update(identification(data))
            res["position_lrt"] = position_lrt(data) if res["identified"] else None
        out[f"K{int(K)}/{tier}"] = res
    return out


def e1m2_model(df: pd.DataFrame, model: str, families: tuple[str, str], B: int = B_DEFAULT) -> dict:
    primary = e1_primary(df)
    cells = {}
    for (K, tier), d in primary.groupby(["K", "tier"]):
        cells[(int(K), str(tier))] = h1m2_cell(d, families, int(K), str(tier), model, B)
    return {"model": model, "outcomes": outcome_counts(df),
            "h1_cells": {f"K{K}/{t}": c for (K, t), c in sorted(cells.items())},
            "h1": h1m2_support(cells), "h1b": h1b_model(primary, model, B),
            "temperature_0": t0_secondary(df)}


def e1m2_decision(models: dict, expected=E1_MODELS) -> dict:
    """H1 holds if at least half the models support it; H1b holds if most (strictly more than half)
    support it, refuted if most do not. The author's stop rule (`e0b-decision` (a)): if no model has,
    at any K and tier, a positional curve whose transfer beats the flat baseline (`beats_flat`),
    click models fit no better than the simple baseline: write up E0, E0b and E1 and stop."""
    missing = [k for k in expected if k not in models]
    n = len(models)
    h1_yes = [k for k, m in models.items() if m["h1"]["supports"]]
    h1b_yes = [k for k, m in models.items() if m["h1b"]["supports"]]
    h1b_no = [k for k, m in models.items() if not m["h1b"]["supports"]]
    beats = {k: [c for c, v in m["h1_cells"].items() if v["beats_flat"]] for k, m in models.items()}
    return {"missing_models": missing,
            "H1": "incomplete" if missing else ("holds" if 2 * len(h1_yes) >= n else "refuted"),
            "H1_supporting": h1_yes,
            "H1b": "incomplete" if missing else ("holds" if 2 * len(h1b_yes) > n
                                                 else "refuted" if 2 * len(h1b_no) > n else "undecided"),
            "H1b_supporting": h1b_yes,
            "beats_flat_cells": beats,
            "stop_rule": "incomplete" if missing else ("continue" if any(beats.values()) else "stop")}


# ---------------------------------------------------------------- loading


def load_exclusions(path) -> tuple[set, dict]:
    """The queries the second-model capability check excludes (PREREGISTRATION.md, Exclusions), from
    `data/label_check.json` as `scripts/09_label_check.py` writes it. Refuses a dry run's file or an
    incomplete check, since the exclusions must come from the real, finished check."""
    from pathlib import Path

    rep = json.loads(Path(path).read_text(encoding="utf-8"))
    if rep.get("dry_run"):
        raise ValueError(f"{path} is a dry run's label check, not the preregistered one")
    if rep.get("stopped") or rep.get("judged") != rep.get("queries"):
        raise ValueError(f"{path}: the label check is incomplete ({rep.get('judged')} of {rep.get('queries')})")
    ex = set(rep["excluded_queries"])
    return ex, {"file": str(path), "file_sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest(),
                "excluded_queries": len(ex)}


def load_parsed(run_dir, experiment: str, models, exclude=frozenset()) -> tuple[dict, dict]:
    """Read `<run_dir>/<experiment>_<model>.parsed.jsonl` for each model that has one. Returns
    (frames by model, notes by model). A model whose records carry more than one model version is
    left out with a note: the preregistration analyses changed versions separately, never pooled.
    Trials of the queries in `exclude` (the label check's exclusions) are dropped and counted."""
    from pathlib import Path

    frames, notes = {}, {}
    for m in models:
        path = Path(run_dir) / f"{experiment}_{m}.parsed.jsonl"
        if not path.exists():
            notes[m] = "no parsed log"
            continue
        df = pd.read_json(path, lines=True, dtype={"cell": str})
        versions = sorted(map(str, df["model_version"].dropna().unique()))
        if len(versions) > 1:
            notes[m] = f"model version changed mid-run {versions}; analyse each version separately"
            continue
        df["capable_positions"] = df["capable_positions"].map(tuple)
        drop = df["query_id"].isin(set(exclude))
        n_ex_q = int(df.loc[drop, "query_id"].nunique())
        df = df.loc[~drop].reset_index(drop=True)
        frames[m] = df
        notes[m] = {"file": str(path), "file_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                    "model_version": versions[0] if versions else None, "trials": int(len(df)),
                    "excluded_by_label_check": {"queries": n_ex_q, "trials": int(drop.sum())}}
    return frames, notes


def is_dry_run(notes: dict) -> bool:
    return any(isinstance(n, dict) and str(n.get("model_version", "")).startswith(("mock", "synthetic"))
               for n in notes.values())


def git_commit() -> str:
    import subprocess

    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    except OSError:
        return "unknown"

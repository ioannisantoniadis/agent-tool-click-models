"""Every number in the short paper, read from `results/` (CLAUDE.md rule 3: results only from code).

`collect(results_dir)` reads the result files written by `10_fit.py`, `11_transfer.py` and
`13_outcome_table.py` and returns a flat dict of formatted strings (keys such as
`e0b.sonnet-5.5.K20.p`) plus generated markdown tables (`table.e0b`, `table.e1`). `render(template,
numbers)` replaces every `{{key}}` in the paper's template and refuses an unknown key. `lint(template)`
lists digits in the template's prose that are not placeholders and not on the allowlist of design
constants (K = 5, positions 1-5, 0.05/8 and the like), so a typed-in result is caught by a test.

Nothing here computes a statistic: it only reads and formats what the preregistered scripts wrote.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

MODEL_NAMES = {"haiku-5.5": "Haiku 5.5", "sonnet-5.5": "Sonnet 5.5", "qwen3.5-9b": "Qwen3.5-9B"}
CELLS_E1 = ["K5/hard", "K5/50", "K20/hard", "K20/50"]
PLACEHOLDER = re.compile(r"\{\{\s*([A-Za-z0-9_.\-/]+)\s*\}\}")


# ---- formatting -------------------------------------------------------------------------------

def f2(x: float) -> str:
    return f"{x:.2f}"


def f3(x: float) -> str:
    return f"{x:.3f}"


def pval(p: float) -> str:
    """p as printed in the paper: three decimals, or one significant digit in powers of ten."""
    if p >= 0.001:
        return f"{p:.3f}"
    mant, exp = f"{p:.1e}".split("e")
    return f"{mant} × 10^{int(exp)}"


def ci(lo: float, hi: float, fmt=f2) -> str:
    return f"[{fmt(lo)}, {fmt(hi)}]"


def count(n: int) -> str:
    return f"{n:,}"


def name(model: str) -> str:
    return MODEL_NAMES.get(model, model)


def names(models: list[str]) -> str:
    ns = [name(m) for m in models]
    if not ns:
        return "none"
    return ns[0] if len(ns) == 1 else ", ".join(ns[:-1]) + " and " + ns[-1]


# ---- collection -------------------------------------------------------------------------------

def _load(results_dir: Path, fname: str) -> dict:
    d = json.loads((results_dir / fname).read_text())
    if d.get("dry_run"):
        raise ValueError(f"{fname} is a dry run; the paper takes real results only")
    return d


def _outcomes(n: dict, prefix: str, d: dict) -> None:
    """Totals and per-model counts from an outcome table (`13_outcome_table.py`)."""
    trials = wrong = chosen = 0
    for m, byK in d["models"].items():
        mt = sum(v["trials"] for v in byK.values())
        mw = sum(v["chosen_wrong"] for v in byK.values())
        mc = sum(v["outcomes"].get("chosen", 0) for v in byK.values())
        nocall = sum(v["outcomes"].get("no_call", 0) for v in byK.values())
        invalid = sum(v["outcomes"].get("invalid", 0) for v in byK.values())
        n[f"{prefix}.{m}.trials"] = count(mt)
        n[f"{prefix}.{m}.chosen"] = count(mc)
        n[f"{prefix}.{m}.wrong"] = count(mw)
        n[f"{prefix}.{m}.no_call"] = count(nocall)
        n[f"{prefix}.{m}.invalid"] = count(invalid)
        trials, wrong, chosen = trials + mt, wrong + mw, chosen + mc
    n[f"{prefix}.trials"] = count(trials)
    n[f"{prefix}.wrong"] = count(wrong)
    n[f"{prefix}.chosen"] = count(chosen)
    n[f"{prefix}.n_models"] = count(len(d["models"]))


def _e0(n: dict, fit: dict) -> None:
    n["e0.decision"] = fit["decision"]["decision"]
    n["e0.B"] = count(fit["B"])
    stop = [m for m, v in fit["decision"]["per_model"].items() if v["stop_type"]]
    n["e0.stop_type_models"] = names(stop)
    for m, v in fit["models"].items():
        for K, c in v["by_K"].items():
            n[f"e0.{m}.K{K}.shuffled_acc"] = f2(c["shuffled_accuracy"])
            n[f"e0.{m}.K{K}.min_cell_acc"] = f2(min(c["cell_accuracy"].values()))


def _e0b(n: dict, fit: dict) -> None:
    dec = fit["decision"]
    n["e0b.decision"] = dec["decision"]
    n["e0b.position_found_models"] = names(dec["position_found_models"])
    rows = ["| Model | K | Accuracy | Spread of β [95% CI] | LR test p | Earlier-tool share [95% CI] | Position found |",
            "|---|---|---|---|---|---|---|"]
    for m, v in fit["models"].items():
        found = dec["per_model"][m]["position_found_at_K"]
        for K, c in v["by_K"].items():
            k = f"e0b.{m}.K{K}"
            cs = c["capable_split"]
            n[f"{k}.acc"] = f3(c["accuracy"])
            n[f"{k}.spread"] = f2(c["spread"])
            n[f"{k}.spread_ci"] = ci(c["spread_lo"], c["spread_hi"])
            n[f"{k}.p"] = pval(c["position_lrt"]["p"])
            n[f"{k}.share"] = f2(cs["earlier_share"])
            n[f"{k}.share_ci"] = ci(cs["earlier_share_lo"], cs["earlier_share_hi"])
            n[f"{k}.a_share_pos1"] = f2(cs["a_share_by_cell"]["1"])
            n[f"{k}.found"] = "yes" if int(K) in found else "no"
            rows.append(f"| {name(m)} | {K} | {n[f'{k}.acc']} | {n[f'{k}.spread']} {n[f'{k}.spread_ci']} | "
                        f"{n[f'{k}.p']} | {n[f'{k}.share']} {n[f'{k}.share_ci']} | {n[f'{k}.found']} |")
    n["table.e0b"] = "\n".join(rows)


def _e1(n: dict, h1: dict) -> None:
    dec = h1["decision"]
    n["e1.H1"] = dec["H1"]
    n["e1.H1b"] = dec["H1b"]
    n["e1.stop_rule"] = dec["stop_rule"]
    n["e1.B"] = count(h1["B"])
    n["e1.beats_flat_cells"] = count(sum(len(v) for v in dec["beats_flat_cells"].values()))
    rows = ["| Model | K / tier | Accuracy c3 / c10 | LR test p | Positional | Transfer MAE | Flat MAE | Earlier-tool share [95% CI] |",
            "|---|---|---|---|---|---|---|---|"]
    ps, n_positional, n_mae_ok, n_above_half, n_famdiff, gains = [], 0, 0, 0, 0, []
    for m, v in h1["models"].items():
        n[f"e1.{m}.supports_H1"] = "yes" if v["h1"]["supports"] else "no"
        b = v["h1b"]
        n[f"e1.{m}.h1b.delta"] = f2(b["delta"])
        n[f"e1.{m}.h1b.delta_ci"] = ci(b["delta_lo"], b["delta_hi"])
        n[f"e1.{m}.h1b.spread_hard"] = f2(b["spread_hard"])
        n[f"e1.{m}.h1b.spread_50"] = f2(b["spread_50"])
        for cell in CELLS_E1:
            c = v["h1_cells"][cell]
            k = f"e1.{m}.{cell.replace('/', '.')}"
            cs = c["capable_split"]
            p = c["position_lrt"]["p"]
            ps.append((p, m, cell))
            n_positional += bool(c["positional"])
            n_mae_ok += c["mae"] <= 0.05
            gains.append(c["mae_flat"] - c["mae"])  # > 0: the transferred curve's error is below the flat one's
            n_above_half += cs["earlier_share_lo"] > 0.5
            n[f"{k}.p"] = pval(p)
            n[f"{k}.mae"] = f3(c["mae"])
            n[f"{k}.mae_flat"] = f3(c["mae_flat"])
            n[f"{k}.share"] = f2(cs["earlier_share"])
            n[f"{k}.share_ci"] = ci(cs["earlier_share_lo"], cs["earlier_share_hi"])
            acc = c["accuracy"]
            K, tier = cell.split("/")
            tier = "hard" if tier == "hard" else "50%"
            rows.append(f"| {name(m)} | {K[1:]} / {tier} | {f3(acc['c3'])} / {f3(acc['c10'])} | {n[f'{k}.p']} | "
                        f"{'yes' if c['positional'] else 'no'} | {n[f'{k}.mae']} | {n[f'{k}.mae_flat']} | "
                        f"{n[f'{k}.share']} {n[f'{k}.share_ci']} |")
            fb = c.get("family_beta_difference")
            if fb is not None:
                last = max(fb["diff"], key=lambda s: int(s.split("-")[0]))
                n[f"{k}.famdiff_last"] = f2(fb["diff"][last])
                n[f"{k}.famdiff_last_ci"] = ci(fb["diff_lo"][last], fb["diff_hi"][last])
                n[f"{k}.famdiff_last_pos"] = last
                a, b = fb["families"].split("-")
                n[f"{k}.famdiff_label"] = f"β_{a} − β_{b}"
                n_famdiff += any(fb["diff_lo"][q] > 0 or fb["diff_hi"][q] < 0 for q in fb["diff"])
            t0 = v.get("temperature_0", {}).get(cell)
            if t0 is not None:
                n[f"{k}.t0.same_choice"] = f2(t0["same_choice_as_twin"])
    t0s = [(float(n[f"e1.{m}.{c.replace('/', '.')}.t0.same_choice"]), m, c)
           for m in h1["models"] for c in CELLS_E1
           if f"e1.{m}.{c.replace('/', '.')}.t0.same_choice" in n]
    if t0s:
        lo, hi = min(t0s), max(t0s)
        n["e1.t0.same_choice_min"], n["e1.t0.same_choice_max"] = f2(lo[0]), f2(hi[0])
    p, m, cell = min(ps)
    n["e1.min_p"] = pval(p)
    n["e1.min_p_where"] = f"{name(m)}, K = {cell.split('/')[0][1:]}, {'hard' if cell.endswith('hard') else '50%'} tier"
    n["e1.n_cells"] = count(len(ps))
    n["e1.n_positional"] = count(n_positional)
    n["e1.mae_below_flat_cells"] = count(sum(g > 0 for g in gains))  # whatever the rule: positional or not
    n["e1.max_mae_gain"] = f3(max(max(gains), 0.0))
    n["e1.n_mae_ok"] = count(n_mae_ok)
    n["e1.n_share_above_half"] = count(n_above_half)
    n["e1.n_famdiff_excl0"] = count(n_famdiff)
    n["table.e1"] = "\n".join(rows)


def collect(results_dir: Path) -> dict[str, str]:
    results_dir = Path(results_dir)
    n: dict[str, str] = {}
    _e0(n, _load(results_dir, "E0_fit.json"))
    _outcomes(n, "e0.out", _load(results_dir, "E0_outcomes.json"))
    _e0b(n, _load(results_dir, "E0b_fit.json"))
    _outcomes(n, "e0b.out", _load(results_dir, "E0b_outcomes.json"))
    _e1(n, _load(results_dir, "E1_h1.json"))
    _outcomes(n, "e1.out", _load(results_dir, "E1_outcomes.json"))
    return n


# ---- rendering and lint -----------------------------------------------------------------------

def render(template: str, numbers: dict[str, str]) -> str:
    missing = sorted({k for k in PLACEHOLDER.findall(template) if k not in numbers})
    if missing:
        raise KeyError(f"no value for placeholder(s): {', '.join(missing)}")
    return PLACEHOLDER.sub(lambda mt: numbers[mt.group(1)], template)


_CITE = re.compile(r"\[(\d+)\]")
_REF_ENTRY = re.compile(r"^(\d+)\. ")


def renumber_references(text: str) -> str:
    """Renumber `[n]` citations by first appearance and rebuild the reference list to match.

    The template cites by the numbers of `docs/paper.md`'s reference list and carries those entries
    under `## References`. Cited entries are kept, renumbered in order of first citation; uncited
    ones are dropped, and a citation with no entry is an error. Anything after the list's entries
    (a closing note in italics) is dropped too.
    """
    head, sep, tail = text.partition("\n## References\n")
    if not sep:
        raise ValueError("no '## References' section")
    entries: dict[int, list[str]] = {}
    cur = None
    for line in tail.splitlines():
        mt = _REF_ENTRY.match(line)
        if mt:
            cur = int(mt.group(1))
            entries[cur] = [line[mt.end():]]
        elif cur is not None and line.startswith("   ") and line.strip():
            entries[cur].append(line.strip())
        elif line.strip():
            cur = None
    order: dict[int, int] = {}
    for mt in _CITE.finditer(head):
        order.setdefault(int(mt.group(1)), len(order) + 1)
    missing = sorted(set(order) - set(entries))
    if missing:
        raise KeyError(f"cited but not in the reference list: {missing}")
    body = _CITE.sub(lambda mt: f"[{order[int(mt.group(1))]}]", head)
    refs = []
    for old, new in sorted(order.items(), key=lambda kv: kv[1]):
        first, *rest = entries[old]
        pad = " " * len(f"{new}. ")
        refs.append(f"{new}. {first}" + "".join(f"\n{pad}{r}" for r in rest))
    return body + sep + "\n" + "\n".join(refs) + "\n"


def render_paper(template: str, numbers: dict[str, str]) -> str:
    """The paper as published: placeholders filled, then references renumbered."""
    return renumber_references(render(template, numbers))


# Design constants and names that may be typed into the template: they are fixed by the
# preregistration or the design, not measured. Anything else with a digit must be a placeholder.
ALLOWED = [
    r"Haiku 5\.5", r"Sonnet 5\.5", r"Qwen3\.5-9B", r"Qwen3-8B", r"GPT-5 mini", r"Claude",
    r"\bE0b?\b", r"\bE[123]\b", r"\bH[1-5]b?\b", r"\bM[0-9]\b", r"\bc(?:3|4|10)\b",
    r"K = 5 and 20", r"K = (?:5|20)\b", r"K ≥ 50", r"\b6[–-]10\b", r"\b11[–-]15\b", r"\b16[–-]20\b",
    r"temperature[- ]0", r"β = 0", r"1\[i capable\]", r"Table [12]\b", r"Figure [12]\b", r"!\[[^\]]*\]\([^)]*\)", r"SHA-256", r"position 1\b", r"β_c(?:3|4|10)\b", r"K ∈ \{5, 20\}", r"positions? 1[–-]5", r"positions? 1[–-]20",
    r"positions 6[–-]10, 11[–-]15 and 16[–-]20", r"\b1[–-]5\b",
    r"0\.05/8", r"0\.05/6", r"0\.00625", r"0\.0083", r"\[0\.40, 0\.60\]", r"\[0\.3, 0\.9\]",
    r"MAE (?:of at most |≤ )0\.05", r"≤ 0\.05", r"≥ 0\.2", r"\b95%", r"\b50%", r"\b100%", r"\b20%",
    r"\bm = [12]\b", r"β_1 = 0", r"β_A", r"β_B", r"\btwo\b",
    r"\b13 cells\b", r"\b1,300 trials\b", r"\b9,360 calls\b", r"\b7,800\b", r"\b1,560\b",
    r"\b100 queries\b", r"\b200 queries\b", r"\b30 words\b", r"\b5 tools\b", r"five",
    r"\[\d+\]",  # reference numbers
    r"\b20\d\d-\d\d-\d\d\b", r"\b20\d\d\b",  # dates
    r"§\d+(?:\.\d+)?", r"\b\d+\.\s",  # section references and list numbering
    r"`[^`]*`",  # code spans (file and function names)
]
_ALLOWED_RE = re.compile("|".join(f"(?:{a})" for a in ALLOWED))


def lint(template: str) -> list[str]:
    """Lines of the template's prose that carry a digit outside placeholders and the allowlist."""
    bad = []
    in_comment = False
    for i, line in enumerate(template.splitlines(), 1):
        if line.startswith("## References"):
            break
        if "<!--" in line:
            in_comment = True
        if not in_comment:
            stripped = _ALLOWED_RE.sub("", PLACEHOLDER.sub("", line))
            if re.search(r"\d", stripped):
                bad.append(f"{i}: {stripped.strip()}")
        if "-->" in line:
            in_comment = False
    return bad

"""The short paper's numbers come from results/ only (CLAUDE.md rule 3)."""

import json
import shutil
from pathlib import Path

import pytest

from clickmodels import paper_numbers as pn

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
TEMPLATE = ROOT / "paper/short.template.md"


def test_render_fills_and_refuses_unknown():
    assert pn.render("p = {{a.b}}, {{ c-d/e }}", {"a.b": "0.01", "c-d/e": "x"}) == "p = 0.01, x"
    with pytest.raises(KeyError, match="missing.key"):
        pn.render("{{missing.key}}", {})


def test_pval_format():
    assert pn.pval(0.0089766) == "0.009"
    assert pn.pval(0.736) == "0.736"
    assert pn.pval(3.5798e-12) == "3.6 × 10^-12"
    assert pn.pval(2.68e-6) == "2.7 × 10^-6"


def test_lint_catches_typed_results_only():
    ok = ("At K = 5 and 20, positions 1–5, Haiku 5.5 and Qwen3.5-9B in E0b (H1b, c10), p < 0.05/8, "
          "95% intervals, `scripts/17_paper.py`, [22], p = {{e1.min_p}}.")
    assert pn.lint(ok) == []
    assert pn.lint("Accuracy was 0.97 overall.") != []
    assert pn.lint("We made 12 wrong choices.") != []
    assert pn.lint("<!--\nnote 0.97\n-->\nfine") == []
    assert pn.lint("fine\n## References\n1. Someone, 2008, pp. 87–94.") == []


def test_template_is_clean_and_complete():
    t = TEMPLATE.read_text()
    assert pn.lint(t) == []
    n = pn.collect(RESULTS)
    out = pn.render_paper(t, n)
    assert "{{" not in out


def test_numbers_match_the_result_files():
    n = pn.collect(RESULTS)
    e0b = json.loads((RESULTS / "E0b_fit.json").read_text())
    c = e0b["models"]["sonnet-5.5"]["by_K"]["20"]
    assert n["e0b.sonnet-5.5.K20.p"] == pn.pval(c["position_lrt"]["p"])
    assert n["e0b.sonnet-5.5.K20.share"] == f"{c['capable_split']['earlier_share']:.2f}"
    e1 = json.loads((RESULTS / "E1_h1.json").read_text())
    assert n["e1.H1"] == e1["decision"]["H1"]
    assert n["e1.stop_rule"] == e1["decision"]["stop_rule"]
    ps = [c["position_lrt"]["p"] for m in e1["models"].values() for c in m["h1_cells"].values()]
    assert n["e1.min_p"] == pn.pval(min(ps))
    assert n["e1.n_positional"] == str(sum(c["positional"] for m in e1["models"].values()
                                           for c in m["h1_cells"].values()))
    out = json.loads((RESULTS / "E0_outcomes.json").read_text())
    assert n["e0.out.wrong"] == str(sum(v["chosen_wrong"] for m in out["models"].values()
                                        for v in m.values()))


def test_refuses_dry_run(tmp_path):
    for f in RESULTS.glob("*.json"):
        shutil.copy(f, tmp_path / f.name)
    d = json.loads((tmp_path / "E1_h1.json").read_text())
    d["dry_run"] = True
    (tmp_path / "E1_h1.json").write_text(json.dumps(d))
    with pytest.raises(ValueError, match="dry run"):
        pn.collect(tmp_path)


def test_rendered_paper_is_current():
    n = pn.collect(RESULTS)
    assert (ROOT / "paper/short.md").read_text() == pn.render_paper(TEMPLATE.read_text(), n), \
        "paper/short.md is stale: run scripts/17_paper.py"


def test_renumber_references_by_first_citation():
    t = ("See [9] and [4][9], then [2].\n\n## References\n\n"
         "2. Two, A. Title.\n   https://x/2\n4. Four, B.\n7. Seven (uncited).\n9. Nine, C.\n\n*note*\n")
    out = pn.renumber_references(t)
    assert out.startswith("See [1] and [2][1], then [3].")
    assert out.split("## References\n")[1] == "\n1. Nine, C.\n2. Four, B.\n3. Two, A. Title.\n   https://x/2\n"
    with pytest.raises(KeyError, match="5"):
        pn.renumber_references("[5]\n## References\n1. One.\n")


def test_paper_references_complete_and_in_order():
    import re
    out = pn.render_paper(TEMPLATE.read_text(), pn.collect(RESULTS))
    body, refs = out.split("\n## References\n")
    cited = [int(c) for c in re.findall(r"\[(\d+)\]", body)]
    firsts = list(dict.fromkeys(cited))
    assert firsts == list(range(1, len(firsts) + 1))
    assert [int(n) for n in re.findall(r"^(\d+)\. ", refs, re.M)] == firsts

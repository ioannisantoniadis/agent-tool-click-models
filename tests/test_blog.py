"""The blog post: every number from the rendered number files, never typed in (CLAUDE.md rule 3)."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from clickmodels import blog
from clickmodels import howto_records as hr
from clickmodels import paper_numbers as pn

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "paper/blog.template.md"


def test_pct():
    assert blog.pct("0.66") == "66%"
    assert blog.pct("0.05") == "5%"
    assert blog.pct("1.00") == "100%"
    for bad in ("0.946", "3,900", "$0.84", "-0.11", "0.5"):
        with pytest.raises(ValueError):
            blog.pct(bad)


def test_with_percents_adds_only_shares():
    n = blog.with_percents({"x.share": "0.54", "share": "1.00", "y.share": "0.946", "z.share": "[0.51, 0.55]",
                            "x.spread": "0.66", "x.famdiff_last": "0.55", "x.a_share_pos1": "0.29"})
    assert n["pct.x.share"] == "54%" and n["pct.share"] == "100%"
    assert not [k for k in n if k.startswith("pct.") and k not in ("pct.x.share", "pct.share")]
    assert n["x.share"] == "0.54"  # originals kept


@pytest.mark.parametrize("line", [
    "It cost $18.47.", "Spent $18.47 <!-- note -->", "We spent $18.47. <!--\nnote\n-->",
    "It cost $18. Then", "made 2047 calls", "made 1234567 calls", "a 95% share", "| $5 |",
    "[18]", "`3,900`", "{{spend total}}", "{{spend.total}", "9,360 calls",
])
def test_lint_catches_typed_numbers_and_broken_placeholders(line):
    assert blog.lint(line) != []


def test_lint_allows_placeholders_names_and_year():
    ok = ("In late 2026 Haiku 5.5, Sonnet 5.5, Qwen3.5-9B, Qwen3-8B and GPT-5 mini cost {{spend.total}} "
          "(<!-- 42 in a comment -->{{pct.e1.x.share}}).\n<!--\nmulti-line 18.47\n-->\n1. fine\n2. too")
    assert blog.lint(ok) == []


def test_merge_refuses_shared_keys():
    assert blog.merge({"a": "1"}, {"b": "2"}) == {"a": "1", "b": "2"}
    with pytest.raises(ValueError):
        blog.merge({"a": "1"}, {"a": "1"})


def test_load_reads_both_files(tmp_path):
    (tmp_path / "numbers.json").write_text(json.dumps({"e1.share": "0.54"}))
    (tmp_path / "how_numbers.json").write_text(json.dumps({"spend.total": "$18.47"}))
    assert blog.load(tmp_path) == {"e1.share": "0.54", "spend.total": "$18.47", "pct.e1.share": "54%"}


def test_template_is_clean_and_every_placeholder_has_a_value():
    t = TEMPLATE.read_text()
    assert blog.lint(t) == []
    numbers = blog.load(ROOT / "paper")
    body = hr.render(t, numbers)  # raises KeyError on a missing value
    assert not pn.PLACEHOLDER.search(body)


def test_rendered_post_is_current():
    r = subprocess.run([sys.executable, str(ROOT / "scripts/20_blog.py"), "--check"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr

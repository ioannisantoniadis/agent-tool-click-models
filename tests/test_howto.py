"""How-this-was-done: facts read from the records, never typed in (CLAUDE.md rule 3)."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from clickmodels import howto_records as hr

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "paper/how-this-was-done.template.md"

STATUS = """---
stage: writing
needs: []
approved:                # comment
  - {id: data-source, limit: $0, date: 2026-10-28, choice: "(a)"}
  - {id: pilot-api, limit: $30, date: 2026-11-03, choice: "as requested"}
run: {started: x}
---

# Status
approved:
  - {id: not-front-matter, limit: $9, date: 2026-11-09}
"""

BUDGET = """| Experiment | Gate id | Planned | Approved limit | Spent so far | Notes |
|---|---|---|---|---|---|
| Pilot (E0, M0) | pilot-api | ~$21 | $30 | **$6.24** | smoke $0.02 |
| Full study | | | | $0 | |
| **Total** | | | | **$18.47** logged (key usage $17.53) | |
"""


def test_parse_approvals_reads_front_matter_only():
    a = hr.parse_approvals(STATUS)
    assert a == [{"id": "data-source", "limit": "$0", "date": "2026-10-28"},
                 {"id": "pilot-api", "limit": "$30", "date": "2026-11-03"}]


def test_parse_budget_takes_the_bold_spend_and_total():
    b = hr.parse_budget(BUDGET)
    assert b["rows"]["Pilot (E0, M0)"] == {"gate": "pilot-api", "spent": 6.24}
    assert b["rows"]["Full study"]["spent"] == 0.0
    assert b["total"] == {"logged": 18.47, "key": 17.53}


def test_parse_deviations_and_log():
    prereg = ("## Stopping rules\n- **2026-01-01 not a deviation**\n## Deviations\n\nintro\n"
              "- **2026-11-06, during E0:** x\n  - **2026-11-07 nested, ignored**\n"
              "- **2026-11-08, before E1.** y\n## After\n- **2026-12-01** z\n")
    assert hr.parse_deviations(prereg) == ["2026-11-06", "2026-11-08"]
    assert hr.parse_deviations("# no section") == []
    log = "| Date | Commit |\n|---|---|\n| 2026-10-28 | abc | x |\n| 2026-10-29 | def | y |\ntext\n"
    assert hr.parse_log(log) == {"rows": 2}


def test_count_tests():
    assert hr.count_tests({"a": "def test_a():\n    pass\ndef helper(): pass\n", "b": "def test_b(): 1"}) == 2


def test_lint_and_render():
    ok = ("On 2026-11-08 (`425ec38`) the $0 decision for E0b at K = 20 cost {{spend.e1}}, "
          "daily at 03:00 UTC, `scripts/19_howto.py`.")
    assert hr.lint(ok) == []
    assert hr.lint("The agent made 118 commits.") != []
    assert hr.lint("It cost $4.39.") != []
    assert hr.lint("<!--\n118 commits\n-->\nfine") == []
    t = "<!-- records-until: 1029dba -->\n<!--\nnote {{not.a.key}}\n-->\n# T\n{{a}} and {{b}}\n"
    assert hr.cutoff_of(t) == "1029dba"
    assert hr.render(t, {"a": "1", "b": "2"}) == "# T\n1 and 2\n"
    with pytest.raises(KeyError):
        hr.render("{{missing}}", {})
    with pytest.raises(ValueError):
        hr.cutoff_of("# no cut-off")


def _git(repo, *args, author="Claude", email="noreply@anthropic.com"):
    env = {**os.environ, "GIT_AUTHOR_NAME": author, "GIT_AUTHOR_EMAIL": email,
           "GIT_COMMITTER_NAME": author, "GIT_COMMITTER_EMAIL": email,
           "GIT_AUTHOR_DATE": "2026-11-01T12:00:00Z", "GIT_COMMITTER_DATE": "2026-11-01T12:00:00Z"}
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, env=env)


def test_commit_roles_and_gate_rows(tmp_path):
    repo = tmp_path
    _git(repo, "init", "-q", "-b", "main")
    status = repo / "STATUS.md"
    # the author's first commit carries a template example that must not count as a request
    status.write_text("needs: []\napproved: []\n\n```yaml\n  - id: g1                  # short\n```\n")
    _git(repo, "add", "."); _git(repo, "commit", "-qm", "start", author="Author", email="a@x")
    status.write_text("needs:\n  - id: g1\napproved: []\n")
    _git(repo, "commit", "-qam", "Request g1")
    status.write_text("needs: []\napproved:\n  - {id: g1, limit: $5, date: 2026-11-03}\n")
    _git(repo, "commit", "-qam", "approve g1", "-m", "Co-Authored-By: Claude X <noreply@anthropic.com>",
         author="Author", email="a@x")
    cs = hr.commits(repo, "HEAD")
    assert [c.role for c in cs] == ["author_direct", "agent", "author_session"]
    rows = hr.gate_rows(repo, "HEAD", hr.parse_approvals("---\n" + status.read_text()))
    (r,) = rows
    assert r["request_commit"] == cs[1].sha and r["requested_by"] == "agent"
    assert r["approval_commit"] == cs[2].sha and r["approval_role"] == "author_session"
    assert r["requested"] == "2026-11-01" and r["wait_days"] == 2
    assert "| `g1` | 2026-11-01" in hr.gates_table(rows)


def test_template_is_clean():
    t = TEMPLATE.read_text()
    assert hr.lint(t) == []
    assert hr.cutoff_of(t)


@pytest.mark.skipif(hr.is_shallow(ROOT), reason="shallow clone: `git fetch --unshallow` to check the render")
def test_rendered_document_is_current():
    r = subprocess.run([sys.executable, str(ROOT / "scripts/19_howto.py"), "--check"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr

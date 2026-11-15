"""Facts for `paper/how-this-was-done.md`, read from the repository's own records.

Every value comes from one fixed commit (the *cut-off*) so the document does not go stale with each
new commit: the git history up to it, and STATUS.md, BUDGET.md, PREREGISTRATION.md,
experiments/LOG.md, results/ and data/label_check.json as they stood in it. Nothing is typed in or
estimated (CLAUDE.md rule 3).

Who did what is read from git authorship: commits by `Claude` are the execution agent's; commits by
the author that carry a `Co-Authored-By: Claude` trailer were made by Claude in an interactive session
at the author's instruction (CLAUDE.md: "telling Claude in a session, which commits as the author");
the author's other commits are their own edits.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from . import paper_numbers as pn

AGENT_NAME = "Claude"
CUTOFF_RE = re.compile(r"<!--\s*records-until:\s*([0-9a-f]{7,40})\s*-->")


# ---- git ---------------------------------------------------------------------------------------

def git(root: Path, *args: str) -> str:
    env = {**os.environ, "TZ": "UTC"}
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True,
                          text=True, env=env).stdout


def is_shallow(root: Path) -> bool:
    return git(root, "rev-parse", "--is-shallow-repository").strip() == "true"


def show(root: Path, rev: str, path: str) -> str:
    return git(root, "show", f"{rev}:{path}")


@dataclass
class Commit:
    sha: str
    day: str          # UTC date, YYYY-MM-DD
    author: str
    subject: str
    via_claude: bool  # body carries a Co-Authored-By: Claude trailer

    @property
    def role(self) -> str:
        if self.author == AGENT_NAME:
            return "agent"
        return "author_session" if self.via_claude else "author_direct"


_SEP = "\x1f"
_END = "\x1e"


def commits(root: Path, rev: str) -> list[Commit]:
    """All commits reachable from `rev`, oldest first."""
    fmt = _SEP.join(["%h", "%ad", "%an", "%s", "%b"]) + _END
    out = git(root, "log", "--reverse", f"--format={fmt}", "--date=format-local:%Y-%m-%d", rev)
    res = []
    for rec in out.split(_END):
        rec = rec.strip("\n")
        if not rec:
            continue
        sha, day, author, subject, body = rec.split(_SEP, 4)
        via = bool(re.search(r"^Co-Authored-By: Claude\b", body, re.M | re.I))
        res.append(Commit(sha, day, author, subject, via))
    return res


def first_commit_matching(root: Path, rev: str, regex: str, path: str = "STATUS.md") -> Commit | None:
    """Oldest commit up to `rev` whose diff of `path` adds or removes a line matching `regex`."""
    fmt = _SEP.join(["%h", "%ad", "%an", "%s", "%b"]) + _END
    out = git(root, "log", "--reverse", f"--format={fmt}", "--date=format-local:%Y-%m-%d",
              "-G", regex, rev, "--", path)
    for rec in out.split(_END):
        rec = rec.strip("\n")
        if rec:
            sha, day, author, subject, body = rec.split(_SEP, 4)
            return Commit(sha, day, author, subject,
                          bool(re.search(r"^Co-Authored-By: Claude\b", body, re.M | re.I)))
    return None


# ---- parsers of the records (pure, tested on synthetic text) -----------------------------------

APPROVED_RE = re.compile(r"^\s*- \{id: ([\w-]+), limit: (\$[\d.,]+), date: (\d{4}-\d\d-\d\d)")


def parse_approvals(status: str) -> list[dict]:
    """The `approved` entries of STATUS.md's front matter: id, limit, date."""
    front = status.split("\n---", 1)[0]
    out, inside = [], False
    for line in front.splitlines():
        if line.startswith("approved:"):
            inside = True
            continue
        if inside:
            m = APPROVED_RE.match(line)
            if m:
                out.append({"id": m[1], "limit": m[2], "date": m[3]})
            elif not line.startswith(" "):
                inside = False
    return out


def money(s: str) -> float:
    return float(s.replace("$", "").replace(",", ""))


def parse_budget(budget: str) -> dict:
    """Per-row spend (the bold amount in 'Spent so far') and the total row of BUDGET.md."""
    rows, total = {}, {}
    header = None
    for line in budget.splitlines():
        if not line.startswith("|") or set(line) <= set("|-: "):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if header is None:
            header = cells
            continue
        spent = cells[header.index("Spent so far")]
        name = cells[0].strip("*")
        if name == "Total":
            m = re.search(r"\*\*(\$[\d.,]+)\*\* logged \(key usage (\$[\d.,]+)\)", spent)
            if m:
                total = {"logged": money(m[1]), "key": money(m[2])}
            continue
        m = re.search(r"\*\*(\$[\d.,]+)\*\*", spent) or re.fullmatch(r"(\$[\d.,]+)", spent)
        rows[name] = {"gate": cells[1], "spent": money(m[1]) if m else None}
    return {"rows": rows, "total": total}


DEVIATION_RE = re.compile(r"^- \*\*(\d{4}-\d\d-\d\d)\b")


def parse_deviations(prereg: str) -> list[str]:
    """Dates of the dated entries in PREREGISTRATION.md's Deviations section."""
    sec = prereg.split("\n## Deviations", 1)
    if len(sec) < 2:
        return []
    body = sec[1].split("\n## ", 1)[0]
    return [m[1] for line in body.splitlines() if (m := DEVIATION_RE.match(line))]


def parse_log(log: str) -> dict:
    """Rows of experiments/LOG.md's run table (one per logged run or step, failed ones included)."""
    rows = [line for line in log.splitlines() if re.match(r"^\| 20\d\d-\d\d-\d\d \|", line)]
    return {"rows": len(rows)}


def count_tests(sources: dict[str, str]) -> int:
    return sum(len(re.findall(r"^def test_", s, re.M)) for s in sources.values())


# ---- collection -------------------------------------------------------------------------------

def _days_between(a: str, b: str) -> int:
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


def gate_rows(root: Path, rev: str, approvals: list[dict]) -> list[dict]:
    rows = []
    for a in approvals:
        gid = re.escape(a["id"])
        req = first_commit_matching(root, rev, rf"^[[:space:]]*- id: {gid}[[:space:]]*$")
        app = first_commit_matching(root, rev, rf"^[[:space:]]*- \{{id: {gid},")
        rows.append({
            **a,
            "requested": req.day if req else None,
            "requested_by": req.role if req else None,
            "request_commit": req.sha if req else None,
            "approval_commit": app.sha if app else None,
            "approval_role": app.role if app else None,
            "wait_days": _days_between(req.day, a["date"]) if req else None,
        })
    return rows


ROLE_TEXT = {"agent": "the agent", "author_session": "the author, via Claude in a session",
             "author_direct": "the author"}


def gates_table(rows: list[dict]) -> str:
    lines = ["| Gate | Requested by the agent | Approved | Committed by | Days waiting | Limit |",
             "|---|---|---|---|---|---|"]
    for r in rows:
        req = f"{r['requested']} (`{r['request_commit']}`)" if r["requested"] else "—"
        wait = str(r["wait_days"]) if r["wait_days"] is not None else "—"
        lines.append(f"| `{r['id']}` | {req} | {r['date']} (`{r['approval_commit']}`) | "
                     f"{ROLE_TEXT[r['approval_role']]} | {wait} | {r['limit']} |")
    return "\n".join(lines)


def _files_at(root: Path, rev: str, prefix: str, suffix: str = ".py") -> dict[str, str]:
    names = git(root, "ls-tree", "-r", "--name-only", rev, "--", prefix).split()
    return {n: show(root, rev, n) for n in names if n.endswith(suffix)}


def usd(x: float) -> str:
    return f"${x:,.2f}"


def collect(root: Path, rev: str) -> dict[str, str]:
    if is_shallow(root):
        raise RuntimeError("shallow clone: run `git fetch --unshallow` so the whole history is read")
    rev = git(root, "rev-parse", "--short", rev).strip()
    cs = commits(root, rev)
    n: dict[str, str] = {"cutoff": rev, "cutoff.day": cs[-1].day}

    # span and commits
    days = sorted({c.day for c in cs})
    n["span.first"], n["span.last"] = days[0], days[-1]
    n["span.days"] = str(_days_between(days[0], days[-1]) + 1)
    n["span.active_days"] = str(len(days))
    roles = [c.role for c in cs]
    n["commits.total"] = f"{len(cs):,}"
    for r in ("agent", "author_session", "author_direct"):
        n[f"commits.{r}"] = str(roles.count(r))
    n["commits.author"] = str(roles.count("author_session") + roles.count("author_direct"))
    n["commits.agent_checkpoint"] = str(sum(c.role == "agent" and c.subject.startswith("E1 checkpoint")
                                            for c in cs))
    n["commits.agent_journal"] = str(sum(c.role == "agent" and "run journal" in c.subject for c in cs))
    n["commits.agent_other"] = str(int(n["commits.agent"]) - int(n["commits.agent_checkpoint"])
                                   - int(n["commits.agent_journal"]))
    n["commits.agent_days"] = str(len({c.day for c in cs if c.role == "agent"}))
    n["commits.claude_md_by_author"] = str(sum(
        1 for c in cs[1:] if c.role != "agent" and "CLAUDE.md" in git(root, "show", "--name-only",
                                                                      "--format=", c.sha).split()))
    n["commits.claude_md_by_agent"] = str(sum(
        1 for c in cs if c.role == "agent" and "CLAUDE.md" in git(root, "show", "--name-only",
                                                                  "--format=", c.sha).split()))

    # gates
    approvals = parse_approvals(show(root, rev, "STATUS.md"))
    rows = gate_rows(root, rev, approvals)
    n["table.gates"] = gates_table(rows)
    n["gates.count"] = str(len(rows))
    n["gates.paid"] = str(sum(money(r["limit"]) > 0 for r in rows))
    n["gates.free"] = str(sum(money(r["limit"]) == 0 for r in rows))
    n["gates.approved_by_agent"] = str(sum(r["approval_role"] == "agent" for r in rows))
    waits = [r["wait_days"] for r in rows if r["wait_days"] is not None]
    n["gates.same_day"] = str(sum(w == 0 for w in waits))
    n["gates.max_wait"] = str(max(waits))
    n["gates.max_wait_id"] = next(r["id"] for r in rows if r["wait_days"] == max(waits))

    # money
    b = parse_budget(show(root, rev, "BUDGET.md"))
    n["spend.total"] = usd(b["total"]["logged"])
    n["spend.key"] = usd(b["total"]["key"])
    for name, key in (("Pilot (E0, M0)", "e0"), ("Label check (before E0)", "label"),
                      ("E0's harder variant (E0b)", "e0b"), ("Minimal experiment (E1, M2)", "e1")):
        n[f"spend.{key}"] = usd(b["rows"][name]["spent"])
    lim = {r["id"]: money(r["limit"]) for r in rows}
    n["limit.pilot"] = usd(lim["pilot-api"])
    n["limit.e0b"], n["limit.e1"] = usd(lim["e0b"]), usd(lim["e1"])

    # paid calls, from the result files' inputs
    calls = {}
    for exp, f in (("e0", "E0"), ("e0b", "E0b"), ("e1", "E1")):
        d = json.loads(show(root, rev, f"results/{f}_outcomes.json"))
        calls[exp] = sum(m["trials"] for m in d["inputs"].values())
    calls["label"] = json.loads(show(root, rev, "data/label_check.json"))["judged"]
    for k, v in calls.items():
        n[f"calls.{k}"] = f"{v:,}"
    n["calls.total"] = f"{sum(calls.values()):,}"

    # preregistration, log, code
    dev = parse_deviations(show(root, rev, "PREREGISTRATION.md"))
    n["prereg.deviations"] = str(len(dev))
    n["prereg.first_deviation"] = dev[0]
    lg = parse_log(show(root, rev, "experiments/LOG.md"))
    n["log.rows"] = str(lg["rows"])
    hc = show(root, rev, "data/handcheck_labels.csv").strip().splitlines()
    n["handcheck.rows"] = str(len(hc) - 1)
    tests = _files_at(root, rev, "tests")
    n["code.tests"] = str(count_tests(tests))
    code = {**_files_at(root, rev, "src"), **_files_at(root, rev, "scripts"), **tests}
    n["code.py_files"] = str(len(code))
    n["code.py_lines"] = f"{sum(s.count(chr(10)) for s in code.values()):,}"
    n["code.scripts"] = str(len(_files_at(root, rev, "scripts")))
    return n


# ---- template --------------------------------------------------------------------------------

# Before the paper's list, so that they match first: the routine's start time, $0 decisions and
# short commit hashes (seven hex digits, as the gate table and the prose cite them).
ALLOWED = [r"03:00 UTC", r"\$0\b", r"\b[0-9a-f]{7}\b"] + pn.ALLOWED
_ALLOWED_RE = re.compile("|".join(f"(?:{a})" for a in ALLOWED))


def lint(template: str) -> list[str]:
    """Lines whose prose carries a digit outside placeholders, comments and the allowlist."""
    bad, in_comment = [], False
    for i, line in enumerate(template.splitlines(), 1):
        if "<!--" in line:
            in_comment = True
        if not in_comment:
            stripped = _ALLOWED_RE.sub("", pn.PLACEHOLDER.sub("", line))
            if re.search(r"\d", stripped):
                bad.append(f"{i}: {stripped.strip()}")
        if "-->" in line:
            in_comment = False
    return bad


def cutoff_of(template: str) -> str:
    m = CUTOFF_RE.search(template)
    if not m:
        raise ValueError("template has no <!-- records-until: <commit> --> line")
    return m[1]


def render(template: str, numbers: dict[str, str]) -> str:
    """The template with its comments (cut-off line included) removed and placeholders filled."""
    text = re.sub(r"<!--.*?-->\n?", "", template, flags=re.S).lstrip("\n")
    return pn.render(text, numbers)

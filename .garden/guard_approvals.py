"""A Claude Code PreToolUse hook: refuse any agent edit that changes `approved` or `declined` in STATUS.md.

Only the author approves or declines (CLAUDE.md, *Requests and approvals*). This hook is a second line of
defence; the garden's check of who committed each approval remains the real control. An interactive
session recording the author's own decision is started with GARDEN_AUTHOR_SESSION=1, which lets the edit
through.

Reads the hook's JSON from stdin; exits 2 with a reason on stderr to block the tool call, 0 to allow it.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import yaml

FIELDS = ("approved", "declined")


def decisions(text: str) -> dict:
    """The `approved` and `declined` lists from a STATUS.md text's front matter (empty if there is none)."""
    if not text.startswith("---\n") or "\n---" not in text[4:]:
        return {}
    try:
        data = yaml.safe_load(text[4 : text.index("\n---", 4)]) or {}
    except yaml.YAMLError:
        return {"unparseable": text[4 : text.index("\n---", 4)]}
    return {f: data.get(f) or [] for f in FIELDS}


def after_edit(tool: str, inp: dict, before: str) -> str | None:
    """The file's text after the tool call, or None if it can't be worked out."""
    if tool == "Write":
        return inp.get("content", "")
    edits = inp.get("edits") if tool == "MultiEdit" else [inp]
    text = before
    for e in edits or []:
        old, new = e.get("old_string", ""), e.get("new_string", "")
        if old not in text:
            return None
        text = text.replace(old, new) if e.get("replace_all") else text.replace(old, new, 1)
    return text


def verdict(event: dict) -> str | None:
    """A reason to block, or None to allow."""
    tool, inp = event.get("tool_name", ""), event.get("tool_input") or {}
    path = Path(inp.get("file_path") or "")
    if tool not in ("Edit", "Write", "MultiEdit") or path.name != "STATUS.md":
        return None
    if os.environ.get("GARDEN_AUTHOR_SESSION") == "1":
        return None
    before = path.read_text() if path.exists() else ""
    after = after_edit(tool, inp, before)
    if after is None:
        return None  # the edit won't apply anyway; the tool will report that itself
    if decisions(before) != decisions(after):
        return (
            "Blocked: this edit changes `approved` or `declined` in STATUS.md. Only the author approves or "
            "declines requests (CLAUDE.md, Requests and approvals). Leave those fields as they are; put new "
            "requests under `needs`."
        )
    return None


def main() -> int:
    reason = verdict(json.load(sys.stdin))
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

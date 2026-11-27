"""Values for the blog post, taken only from the two rendered number files (CLAUDE.md rule 3).

The post draws on the short paper (`paper/numbers.json`, read from `results/`) and on the account of
how the study was run (`paper/how_numbers.json`, read from the records). Each of those files is
checked against its own source by its own test, so the post reads them rather than the sources.
The only thing added here is a percentage form of shares, for prose.

The post has its own lint, stricter than the paper's: it removes comments exactly as rendering does
(so a number beside an inline comment is still caught), then allows only model names, the year and list numbering,
and refuses any other digit and any leftover brace.
"""

import json
import re
from pathlib import Path

SOURCES = ("numbers.json", "how_numbers.json")
_SHARE = re.compile(r"^(?:0\.\d\d|1\.00)$")
_SHARE_KEY = re.compile(r"(?:^|\.)share$")  # keys that hold a proportion, not a spread or a beta
ALLOWED = [r"Haiku 5\.5", r"Sonnet 5\.5", r"Qwen3\.5-9B", r"Qwen3-8B", r"GPT-5 mini", r"\b2026\b",
           r"^\d\.\s"]  # the last: numbering at the start of a list item
_ALLOWED_RE = re.compile("|".join(f"(?:{a})" for a in ALLOWED))
_COMMENT = re.compile(r"<!--.*?-->", re.S)
_PLACEHOLDER = re.compile(r"\{\{\s*[A-Za-z0-9_.\-/]+\s*\}\}")


def merge(*parts: dict[str, str]) -> dict[str, str]:
    """Union of the number files; a key in two files is refused, since it could disagree."""
    out: dict[str, str] = {}
    for part in parts:
        clash = sorted(set(out) & set(part))
        if clash:
            raise ValueError(f"keys in more than one number file: {clash}")
        out.update(part)
    return out


def pct(share: str) -> str:
    """A two-decimal share as a whole percentage: '0.66' -> '66%'."""
    if not _SHARE.match(share):
        raise ValueError(f"not a two-decimal share: {share!r}")
    return f"{round(float(share) * 100)}%"


def with_percents(numbers: dict[str, str]) -> dict[str, str]:
    """`numbers` plus `pct.<key>` for every key named `...share` whose value is a two-decimal share."""
    extra = {f"pct.{k}": pct(v) for k, v in numbers.items()
             if _SHARE_KEY.search(k) and isinstance(v, str) and _SHARE.match(v)}
    return merge(numbers, extra)


def lint(template: str) -> list[str]:
    """Lines of the comment-free template that carry a digit or a brace outside a placeholder."""
    bad = []
    for i, line in enumerate(_COMMENT.sub("", template).splitlines(), 1):
        rest = _ALLOWED_RE.sub("", _PLACEHOLDER.sub("", line))
        if re.search(r"[\d{}]", rest):
            bad.append(f"{i}: {rest.strip()}")
    return bad


def load(paper_dir: Path) -> dict[str, str]:
    return with_percents(merge(*(json.loads((paper_dir / s).read_text()) for s in SOURCES)))

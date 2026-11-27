"""Values for the blog post, taken only from the two rendered number files (CLAUDE.md rule 3).

The post draws on the short paper (`paper/numbers.json`, read from `results/`) and on the account of
how the study was run (`paper/how_numbers.json`, read from the records). Each of those files is
checked against its own source by its own test, so the post reads them rather than the sources.
The only thing added here is a percentage form of shares, for prose.
"""

import json
import re
from pathlib import Path

SOURCES = ("numbers.json", "how_numbers.json")
_SHARE = re.compile(r"^(?:0\.\d\d|1\.00)$")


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
    """`numbers` plus `pct.<key>` for every value that is a two-decimal share."""
    extra = {f"pct.{k}": pct(v) for k, v in numbers.items() if isinstance(v, str) and _SHARE.match(v)}
    return merge(numbers, extra)


def load(paper_dir: Path) -> dict[str, str]:
    return with_percents(merge(*(json.loads((paper_dir / s).read_text()) for s in SOURCES)))

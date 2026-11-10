"""Render the short paper from its template, with every number read from `results/`.

    uv run python scripts/17_paper.py            # writes paper/short.md and paper/numbers.json
    uv run python scripts/17_paper.py --check    # exit 1 if short.md is stale or the template lints

The template (`paper/short.template.md`) holds the prose and `{{key}}` placeholders; the values come
from `clickmodels.paper_numbers.collect`, which only reads and formats the result files written by the
preregistered analyses. Refuses to render if a placeholder has no value or the template carries a
digit that is neither a placeholder nor a design constant (CLAUDE.md rule 3).
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from clickmodels import paper_numbers as pn  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=ROOT / "results", type=Path)
    ap.add_argument("--template", default=ROOT / "paper/short.template.md", type=Path)
    ap.add_argument("--out", default=ROOT / "paper/short.md", type=Path)
    ap.add_argument("--numbers", default=ROOT / "paper/numbers.json", type=Path)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()

    template = a.template.read_text()
    bad = pn.lint(template)
    if bad:
        print("template has digits that are not placeholders or design constants:", *bad, sep="\n  ")
        return 1
    numbers = pn.collect(a.results)
    text = pn.render_paper(template, numbers)
    nums = json.dumps({k: v for k, v in sorted(numbers.items()) if not k.startswith("table.")},
                      indent=1, ensure_ascii=False) + "\n"
    if a.check:
        stale = [p for p, want in ((a.out, text), (a.numbers, nums))
                 if not p.exists() or p.read_text() != want]
        for p in stale:
            print(f"stale: {p} (re-run scripts/17_paper.py)")
        return 1 if stale else 0
    a.out.write_text(text)
    a.numbers.write_text(nums)
    print(f"wrote {a.out} and {a.numbers}: {len(numbers)} values, "
          f"{len(pn.PLACEHOLDER.findall(template))} placeholders")
    return 0


if __name__ == "__main__":
    sys.exit(main())

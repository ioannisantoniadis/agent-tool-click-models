"""Render `paper/blog.md`, the draft blog post, from `paper/blog.template.md`.

    uv run python scripts/20_blog.py            # writes paper/blog.md
    uv run python scripts/20_blog.py --check    # exit 1 if blog.md is stale or the template lints

Every number comes from `paper/numbers.json` and `paper/how_numbers.json` (`clickmodels.blog`).
Refuses to render if a placeholder has no value or the template carries a typed-in number.
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from clickmodels import blog  # noqa: E402
from clickmodels import howto_records as hr  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--template", default=ROOT / "paper/blog.template.md", type=Path)
    ap.add_argument("--out", default=ROOT / "paper/blog.md", type=Path)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()

    template = a.template.read_text()
    bad = blog.lint(template)
    if bad:
        print("template has digits that are not placeholders or allowed names:", *bad, sep="\n  ")
        return 1
    text = hr.render(template, blog.load(ROOT / "paper"))
    if a.check:
        if not a.out.exists() or a.out.read_text() != text:
            print(f"stale: {a.out} (re-run scripts/20_blog.py)")
            return 1
        return 0
    a.out.write_text(text)
    print(f"wrote {a.out}: {len(text.split())} words")
    return 0


if __name__ == "__main__":
    sys.exit(main())

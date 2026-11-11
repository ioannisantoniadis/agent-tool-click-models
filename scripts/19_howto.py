"""Render `paper/how-this-was-done.md`, how the study was run, from the repository's own records.

    uv run python scripts/19_howto.py            # writes paper/how-this-was-done.md and paper/how_numbers.json
    uv run python scripts/19_howto.py --check    # exit 1 if either is stale or the template lints

The template names a cut-off commit (`<!-- records-until: <sha> -->`); every value is read by
`clickmodels.howto_records.collect` from the git history and the record files as they stood in that
commit, so later commits do not make the output stale. Needs the full history (not a shallow clone).
Refuses to render if a placeholder has no value or the template carries a typed-in number.
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from clickmodels import howto_records as hr  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--template", default=ROOT / "paper/how-this-was-done.template.md", type=Path)
    ap.add_argument("--out", default=ROOT / "paper/how-this-was-done.md", type=Path)
    ap.add_argument("--numbers", default=ROOT / "paper/how_numbers.json", type=Path)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()

    template = a.template.read_text()
    bad = hr.lint(template)
    if bad:
        print("template has digits that are not placeholders or allowed names:", *bad, sep="\n  ")
        return 1
    numbers = hr.collect(ROOT, hr.cutoff_of(template))
    text = hr.render(template, numbers)
    nums = json.dumps({k: v for k, v in sorted(numbers.items()) if not k.startswith("table.")},
                      indent=1, ensure_ascii=False) + "\n"
    if a.check:
        stale = [p for p, want in ((a.out, text), (a.numbers, nums))
                 if not p.exists() or p.read_text() != want]
        for p in stale:
            print(f"stale: {p} (re-run scripts/19_howto.py)")
        return 1 if stale else 0
    a.out.write_text(text)
    a.numbers.write_text(nums)
    print(f"wrote {a.out} and {a.numbers}: {len(numbers)} values from records up to {numbers['cutoff']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Check STATUS.md's front matter against .garden/status.schema.json (the contract with the idea garden).

    python .garden/check_status.py [path/to/STATUS.md]

Exits 0 when it matches, 1 with one line per problem when it doesn't. Needs PyYAML and jsonschema
(`uv run --with pyyaml --with jsonschema python .garden/check_status.py` works without installing them).
Run by the pre-push check and by CI; the garden runs the same check on its side.
"""

from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

import jsonschema
import yaml

SCHEMA = Path(__file__).with_name("status.schema.json")


def front_matter(text: str) -> dict:
    """The YAML block between the first two `---` lines, with dates and times turned into ISO strings."""
    if not text.startswith("---\n") or "\n---" not in text[4:]:
        raise ValueError("STATUS.md has no front matter (a YAML block between --- lines at the top)")
    data = yaml.safe_load(text[4 : text.index("\n---", 4)]) or {}
    return json.loads(json.dumps(data, default=lambda v: v.isoformat() if isinstance(v, dt.date) else str(v)))


def problems(text: str, schema: dict | None = None) -> list[str]:
    """Every way the front matter breaks the contract, as readable lines; empty when it matches."""
    try:
        data = front_matter(text)
    except (ValueError, yaml.YAMLError) as e:
        return [" ".join(str(e).split())]
    validator = jsonschema.Draft202012Validator(schema or json.loads(SCHEMA.read_text()))
    out = []
    for err in sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path)):
        where = ".".join(str(p) for p in err.absolute_path) or "(front matter)"
        out.append(f"{where}: {err.message}")
    return out


def main(argv: list[str]) -> int:
    path = Path(argv[1] if len(argv) > 1 else "STATUS.md")
    found = problems(path.read_text())
    for line in found:
        print(f"{path}: {line}")
    if not found:
        print(f"{path}: matches the contract")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

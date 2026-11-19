"""Check the post-mortems' front matter against .garden/post-mortem.schema.json (CLAUDE.md, Post-mortems).

    python .garden/check_post_mortems.py [docs/post-mortems]

Every file in the folder except TEMPLATE.md is a post-mortem: named <date>-<slug>.md, with front matter that
matches the schema and the same date as its name. The idea garden collects them by that name. Exits 0 when
all match (or there are none), 1 with one line per problem. Needs PyYAML and jsonschema; the pre-push check
runs it with `uv run --with pyyaml --with jsonschema`.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import sys
from pathlib import Path

import jsonschema
import yaml

SCHEMA = Path(__file__).with_name("post-mortem.schema.json")
NAME = re.compile(r"^(\d{4}-\d{2}-\d{2})-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
TEMPLATE = "TEMPLATE.md"


def front_matter(text: str) -> dict:
    """The YAML block between the first two `---` lines, with dates turned into ISO strings."""
    if not text.startswith("---\n") or "\n---" not in text[4:]:
        raise ValueError("no front matter (a YAML block between --- lines at the top)")
    data = yaml.safe_load(text[4 : text.index("\n---", 4)]) or {}
    return json.loads(json.dumps(data, default=lambda v: v.isoformat() if isinstance(v, dt.date) else str(v)))


def problems(name: str, text: str, schema: dict | None = None) -> list[str]:
    """How one post-mortem breaks the rules, as readable lines; empty when it matches."""
    m = NAME.match(name)
    if not m:
        return ["name it <date>-<slug>.md: a date, then lowercase words joined by hyphens"]
    try:
        data = front_matter(text)
    except (ValueError, yaml.YAMLError) as e:
        return [" ".join(str(e).split())]
    validator = jsonschema.Draft202012Validator(schema or json.loads(SCHEMA.read_text()))
    out = [
        f"{'.'.join(str(p) for p in err.absolute_path) or '(front matter)'}: {err.message}"
        for err in sorted(validator.iter_errors(data), key=lambda e: [str(p) for p in e.absolute_path])
    ]
    if not out and data["date"] != m.group(1):
        out.append(f"date: {data['date']} is not the date in the file's name ({m.group(1)})")
    return out


def main(argv: list[str]) -> int:
    folder = Path(argv[1] if len(argv) > 1 else "docs/post-mortems")
    paths = sorted(p for p in folder.glob("*.md") if p.name != TEMPLATE) if folder.is_dir() else []
    found = [f"{p}: {line}" for p in paths for line in problems(p.name, p.read_text())]
    for line in found:
        print(line)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

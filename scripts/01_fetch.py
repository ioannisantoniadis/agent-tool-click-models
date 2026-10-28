"""Fetch the BiasBusters source files at the pinned commit and check their SHA-256.

    uv run python scripts/01_fetch.py [--dest data/raw/biasbusters]

Only the four files the catalog uses are checked out (a sparse, blob-filtered clone, a few MB). The
repository has no license, so `data/raw/` is ignored by git; the commit and checksums are pinned in
`src/clickmodels/biasbusters.py`.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from clickmodels import biasbusters as bb  # noqa: E402


def git(*args, cwd=None):
    subprocess.run(["git", *args], cwd=cwd, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", default="data/raw/biasbusters")
    args = ap.parse_args()
    dest = Path(args.dest)
    if not (dest / ".git").exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        git("clone", "--quiet", "--filter=blob:none", "--no-checkout", bb.REPO, str(dest))
    git("sparse-checkout", "set", "--no-cone", *bb.FILES, cwd=dest)
    git("checkout", "--quiet", bb.COMMIT, cwd=dest)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=dest, check=True,
                          capture_output=True, text=True).stdout.strip()
    if head != bb.COMMIT:
        sys.exit(f"checked out {head}, expected {bb.COMMIT}")
    sums = bb.verify(dest)
    print(json.dumps({"repo": bb.REPO, "commit": head, "sha256": sums}, indent=2))


if __name__ == "__main__":
    main()

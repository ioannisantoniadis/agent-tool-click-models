# Experiment log

One entry per run, newest last, failed and abandoned runs included.

| Date | Commit | Script and arguments | Models and data (versions) | Seed | Hardware | Time | Cost | Outputs | Notes |
|---|---|---|---|---|---|---|---|---|---|
| 2026-10-28 | 567a4d5 | `scripts/01_fetch.py` (defaults) | BiasBusters `bdebc4ae796509222be24c7e985ebe183aa280f0`, 4 files, SHA-256 verified (pinned in `src/clickmodels/biasbusters.py`) | — | cloud container, 4 vCPU, Python 3.11.17 | 3 s | $0 | `data/raw/biasbusters/` (not committed; no license) | sparse, blob-filtered clone |
| 2026-10-28 | 567a4d5 | `scripts/02_catalog.py` (defaults: `--schemas empty`) | the files above; scikit-learn 1.9.1 TF-IDF | split and filler keys hashed with MASTER_SEED 20261027 | same | 5 s | $0 | `data/near_misses.json` (sha256 f654e235…), `data/splits.json` (e1934a5c…), `data/derived/catalog_empty.json` (27bc67ca…), `data/derived/handcheck.csv` (02efbf6c…) | 438 tools, 1,000 queries; near-misses mined for c4, c3, c10 only; E0 = c4, E1 = c3 + c10. Re-run gives identical hashes |

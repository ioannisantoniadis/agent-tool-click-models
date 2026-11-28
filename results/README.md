# Results

Only files written by scripts in this repo, from runs logged in `experiments/LOG.md`. Nothing here
is typed in by hand.

| File | Written by | From | Status |
|---|---|---|---|
| `E0_fit.json` | `scripts/10_fit.py` (B = 2,000) | the E0 run of 2026-11-06 (`experiments/LOG.md`) | preregistered E0 analysis and decision: `author_decides` |
| `E0_outcomes.json` | `scripts/13_outcome_table.py` | the same run | **exploratory** outcome table: 0 wrong-tool choices in 3,900 trials, so E0's β curves are not identified |
| `E0b_fit.json` | `scripts/10_fit.py --experiment E0b` (B = 2,000) | the E0b run of 2026-11-07 (`experiments/LOG.md`) | preregistered E0b analysis and decision (PREREGISTRATION.md, Deviations, 2026-11-07): **`position_found`** (Sonnet 5.5 at K = 5 and 20, Qwen3.5-9B at K = 20) |
| `E0b_outcomes.json` | `scripts/13_outcome_table.py --experiment E0b` | the same run | **exploratory** outcome table: again 0 wrong-tool choices in 3,900 trials; every choice is between the two capable tools |
| `E1_h1.json` | `scripts/11_transfer.py --runs data/derived/runs/e1` (B = 2,000) | the E1 run of 2026-11-08 (`experiments/LOG.md`) | preregistered E1 analysis (PREREGISTRATION.md, Deviations, 2026-11-08): **H1 refuted, H1b refuted, stop rule `stop`**. No (model, K, tier) curve is positional at 0.05/8, so no cell meets the rule's transfer condition, for Haiku 5.5 or Qwen3.5-9B. The transferred curve's error is below the flat curve's in 1 of 8 cells (Qwen3.5-9B, K = 5, 50% tier: MAE 0.0448 against 0.0461), a cell with no positional curve |
| `E1_outcomes.json` | `scripts/13_outcome_table.py --experiment E1` | the same run | **exploratory** outcome table: wrong-tool choices are rare (Haiku 15 of 9,317 chosen, Qwen 68 of 9,322) |

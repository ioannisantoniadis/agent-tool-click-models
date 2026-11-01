# Compute budget: Agents Are Users Too: Click Models for How LLM Agents Pick Tools From a Ranked List

Planned figures come from the compute budget in `docs/paper.md`. Spending happens only under a gate
the author approved in `STATUS.md`, never beyond its limit. Record spend as it happens.

| Experiment | Gate id | Planned (GPU-hours or API $) | Approved limit | Spent so far | Notes |
|---|---|---|---|---|---|
| Pilot (E0, M0) | pilot-api (requested) | ~$21 API (see STATUS.md); code's worst-case bound $23.82 | not yet approved | $0 | 2026-10-29 and 2026-10-30 mock dry runs: $0; worst-case bound with normalised descriptions $21.27 |
| Minimal experiment (E1, M2) | | ~$130 (paper estimate) | | $0 | 2026-10-31 mock dry run of the 6,000-trial E1 design: $0; worst-case bound per model at max_tokens 1024: Sonnet $88.60, Haiku $4.43, Qwen $3.49; 2026-11-01 GPT-5 mini mock dry run: $0, worst-case bound $15.24 (unverified price) |
| Full study | | | | $0 | |
| **Total** | | | | | |

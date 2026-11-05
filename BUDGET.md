# Compute budget: Agents Are Users Too: Click Models for How LLM Agents Pick Tools From a Ranked List

Planned figures come from the compute budget in `docs/paper.md`. Spending happens only under a gate
the author approved in `STATUS.md`, never beyond its limit. Record spend as it happens.

| Experiment | Gate id | Planned (GPU-hours or API $) | Approved limit | Spent so far | Notes |
|---|---|---|---|---|---|
| Pilot (E0, M0) | pilot-api | ~$21 API (see STATUS.md); code's worst-case bound $23.82 | $30 (approved 2026-11-03; also the OpenRouter key's credit limit) | $0 | 2026-10-29 and 2026-10-30 mock dry runs: $0; worst-case bound with normalised descriptions $21.27; 2026-11-04 free checks only (GET /api/v1/key: $0 used; model list); bound with Qwen3.5-9B instead of the unavailable Qwen3-8B: $20.93; 2026-11-05 no paid call (E0 waits for `label-check`); the label check's worst case would add $2.76 with GPT-5 mini (requested under this gate, $3 cap) |
| Minimal experiment (E1, M2) | | ~$130 (paper estimate) | | $0 | 2026-10-31 mock dry run of the 6,000-trial E1 design: $0; worst-case bound per model at max_tokens 1024: Sonnet $88.60, Haiku $4.43, Qwen $3.49; 2026-11-01 GPT-5 mini mock dry run: $0, worst-case bound $15.24 (unverified price); 2026-11-04 mock dry run of the 8,600-trial design (e1-power c), prices verified: Sonnet $126.98, GPT-5 mini $21.85, Qwen3.5-9B $2.70 (Qwen3-14B $3.80), Haiku $6.35 |
| Full study | | | | $0 | |
| **Total** | | | | | |

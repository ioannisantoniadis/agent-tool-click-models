# Compute budget: Agents Are Users Too: Click Models for How LLM Agents Pick Tools From a Ranked List

Planned figures come from the compute budget in `docs/paper.md`. Spending happens only under a gate
the author approved in `STATUS.md`, never beyond its limit. Record spend as it happens.

| Experiment | Gate id | Planned (GPU-hours or API $) | Approved limit | Spent so far | Notes |
|---|---|---|---|---|---|
| Pilot (E0, M0) | pilot-api | ~$21 API (see STATUS.md); code's worst-case bound $20.93 for E0 | $30 (approved 2026-11-03; also the OpenRouter key's credit limit; `label-check` counts inside it) | **$6.24** | 2026-10-29 to 2026-11-05: mock dry runs and free checks only, $0. 2026-11-06: smoke test $0.0186 (9 calls); E0 $6.22 (3,900 calls: Haiku $0.358, Sonnet $5.627, Qwen3.5-9B $0.236), run with --limit $29 ($30 minus the label check). Logged figures; the key reports $6.72 used for everything to date (label check included), $23.28 left |
| Label check (before E0) | label-check | worst case $2.76, likely ~$1 | $3 (approved 2026-11-05, inside pilot-api's $30) | **$0.84** | 2026-11-06: 300 GPT-5 mini calls, complete |
| E0's harder variant (E0b) | e0b | about $6.5 (E0's actual $6.22 for the same 3 × 1,300 calls); worst case $20.92 at max_tokens 1024 (mock dry run) | $21 (approved 2026-11-07), paid through the pilot-api key | **$7.00** | 2026-11-07: design, dry run and decision-rule check $0; the run, 3,900 calls, complete: Haiku $0.414, Sonnet $6.328, Qwen3.5-9B $0.262, total $7.004 logged; per-process limits summed to $21. The key reports $6.64 for it ($13.36 used in all, $16.64 left) |
| Minimal experiment (E1, M2) | e1 | ~$130 (paper estimate); cheap-first redesign 2026-11-08: about $4.8 projected, $9.89 worst case | $10 (approved 2026-11-08), paid through the pilot-api key; enforced in code as Haiku $7.00 + Qwen $3.00, each process counting all spend logged under e1 | **$4.39** (complete; key count $4.16) | 2026-10-31 mock dry run of the 6,000-trial E1 design: $0; worst-case bound per model at max_tokens 1024: Sonnet $88.60, Haiku $4.43, Qwen $3.49; 2026-11-01 GPT-5 mini mock dry run: $0, worst-case bound $15.24 (unverified price); 2026-11-04 mock dry run of the 8,600-trial design (e1-power c), prices verified: Sonnet $126.98, GPT-5 mini $21.85, Qwen3.5-9B $2.70 (Qwen3-14B $3.80), Haiku $6.35; 2026-11-08: E1 rebuilt on two-capable lists for Haiku 5.5 and Qwen3.5-9B only (`e0b-decision` (a), worst case at most $10): mock dry run $0, worst-case bound at max_tokens 1024 Haiku $6.93, Qwen3.5-9B $2.96, total $9.89 for 9,360 calls each; gate `e1` requested with a $10 limit; 2026-11-08 run: smoke calls (5 per model; temperature 0 accepted), then Haiku complete, 9,360 calls, $2.628 (worst case $6.93); Qwen complete, 9,360 calls, $1.757 (worst case $2.96). E1 total $4.385 logged of the $10 limit |
| Full study | | | | $0 | |
| **Total** | | | | **$18.47** logged (key usage $17.53) | |

## People's time

Hours people spend on the project, recorded like money (`CLAUDE.md`, *People's time*). Hours that
were never logged are marked so rather than estimated after the fact.

| Who | Task | Request | Planned | Actual |
|---|---|---|---|---|
| The author | Hand check of the 90 near-miss tools (2026-11-04) | `catalog-design` | not stated | not recorded |
| The author | Read the blog-post draft and decide (2026-11-27: not published) | `blog-post`, `blog-publish` | about 1–2 hours (estimate, to edit and publish) | not recorded; editing and publishing not done |

## Loaded credit

Recorded by the agent at the start of any run that may spend: each provider's balance, read with a
free request (`CLAUDE.md`, *Spending*). For an OpenRouter key, its remaining limit.

| Provider | Balance or remaining limit | Read on |
|---|---|---|
| OpenRouter (`pilot-api` key) | $12.47 remaining of the $30 limit ($17.53 used) | 2026-11-28 |

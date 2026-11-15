# Instructions for agents working in this repo

This is a research project spun off from the idea garden (https://github.com/ioannisantoniadis/idea-garden/tree/main/ideas/human/2026-10-26-position-bias-agent-tool-selection). `README.md` is the
experiment plan; `docs/paper.md` is the research proposal, with its reviews and sources beside it;
`paper/` will hold the submission.

The rules below protect the result. Follow them even when it's inconvenient.

1. **Preregister first.** Before any experiment runs, `PREREGISTRATION.md` must be complete and
   committed: hypotheses, the measures, the thresholds that decide each hypothesis, the analysis, and
   what would make us stop. Copy them from §5 of `docs/paper.md` and make them exact. After the first
   experiment, change it only in a dated "Deviations" section that says why.
2. **Minimal experiment first.** Run the plan's minimal experiment before anything else, then stop
   and record the decision (continue, change course, or stop) in `STATUS.md` and the log.
3. **Results come only from code.** Every number in `results/` and in the paper is produced by a
   script in this repo from a logged run. Never type, estimate or "fill in" a result. If a run fails,
   the result is missing, not guessed.
4. **Log every run** in `experiments/LOG.md`: date, git commit, script and arguments, model and data
   versions, seed, hardware, wall-clock time, cost, and where the outputs are. Failed and abandoned
   runs too.
5. **Track the budget** in `BUDGET.md`: planned, approved limit and spent, per experiment. Spending
   happens only under an approved gate (below) and never beyond its limit.
6. **Argue, reference and test every method before it reaches the author.** New methods, measures
   and definitions are welcome; unexamined ones are not. Every methodological choice (a definition,
   measure, threshold, scale, statistic, sample size, exclusion, prompt or annotation rule) either comes
   from `docs/paper.md` as the author approved it, or arrives with: the reasoning for it; the closest
   published standard or prior work, cited and checked, and how and why the choice departs from it;
   a test of it (on synthetic data with a known answer, a small pilot, or by applying it to real
   examples); and a challenge: the strongest objection a skeptical reviewer would raise, and whether the
   test answers it. Put this in the proposal, mark the choice **[spec]** in `PREREGISTRATION.md`, and
   add it to a `$0` decision under `needs`; it is not settled until the author decides. Never change a
   definition, threshold or rule so that items, data or a hypothesis come out as hoped; fix the items or
   report the result. (Added 2026-11-14.)
7. **Report what happened, including nulls.** A refuted hypothesis is a result. Don't change the
   analysis after seeing the data to rescue it; if you explore, label it exploratory.
8. **Pilot every human task** before the full one (below, *People's time*).
9. Keep `STATUS.md` current; its front matter is how the garden follows this project. Don't push to
   other repos, submit, or post preprints unless the author asks.

## Gates: ask before spending

Anything that spends money or is heavy needs the author's approval first: paid API calls, GPU time,
downloads over 5 GB, new accounts or API keys, contacting people, publishing. Before such a step, add
a request under `needs` in `STATUS.md` (an id, what it is, the estimated cost and how you worked it
out, a recommended hard limit, and cheaper options), commit, and stop there; work on anything else
that isn't gated. Continue only once its id appears under `approved`. Never add, change or remove
entries under `approved`: only the author approves (by editing it, or by telling Claude in a session,
which commits as the author). The garden reports who committed every new approval, and one committed
by you is flagged as not the author's. Never exceed the approved limit. Enforce it in code as well
(estimate before starting, stop at the limit) and record actual spend in `BUDGET.md`.

For GPU work, use the provider's API with the author's prepaid credit as the hard ceiling, and also stop
each run at the approved runtime: compute the maximum cost (rate × hours) before starting, set the
instance to terminate at that time, and terminate it in a `finally` block. Never leave an instance
running. For paid model APIs, use the key the author provides for this project, and count calls and
tokens against the approved limit as you go.

### Spending: cheapest informative step first

The author funds these projects out of pocket and wants them close to free. Spend more only when the
expected output justifies it, which for research means at least a blog post and ideally a conference
or workshop paper. So every paid request under `needs` also states:

1. **the projected actual cost and the worst case**, and how each was worked out (past runs' actual
   spend against their bound is the best guide);
2. **what output it makes possible if it works** (blog post, workshop paper, conference paper), and
   your honest estimate of how likely that is;
3. **what happens if it doesn't work**: what is still publishable, and whether the project should stop.

Design for the cheapest step that can answer the question. Run small or open models first, and ask for
a frontier model only after a cheap run has shown a signal, sized to the specific question the frontier
run answers (for example, "does the effect hold for the models people deploy?"), not the full design.
Stay within the credit the author has already loaded where you can. A request that needs more money must
say why the output justifies it; whether to add money is the author's call.

## People's time: pilot every human task before the full one

Any step that asks people to rate, label, annotate, judge, check or be interviewed (the author
included) spends their hours, and a flaw found after the hours are spent can sink the study: in
pain-axis-validity (2026-11-13), rater 1's full 390-item sheet showed that the instructions could not
produce the labels one condition needed, so 34 of its 60 items were lost and the study's kill signal
nearly fired for the wrong reason. These rules exist so that never happens again.

1. **Treat people's hours as a cost.** A human task is a gated request under `needs` like a paid one:
   who does it, how many items, the estimated hours, and what the hours buy.
2. **Ground the instructions, and test them.** Each label a person assigns needs a definition with a
   stated basis: an established annotation scheme or procedure where one fits (for example MIP/MIPVU
   for metaphor, MAGPIE's guidelines for idiomatic versus literal use, HIP for hyperbole), cited; or,
   where the design needs something new, the reasoning, the closest standard and how it departs, agreed
   by the author before any rater sees it. Never adjust a definition so that items reach their intended
   labels: if items fail a sound definition, fix the items. (Added 2026-11-14, after
   pain-axis-validity's version 2 instructions redefined "literal" to rescue its literal items and
   rater 1 caught it.) Then **check the instructions against the design** before anyone sees them: for every condition or category, read the written definitions as a careful newcomer would and confirm that the labels the
   design needs (the intended labels, the inclusion rule) follow from them for typical items and for
   the borderline ones. Rate a stratified sample yourself strictly by the text (at least 5 items per
   condition) and put every case where the text is ambiguous into the instructions as a worked example.
3. **Build the yield check first.** Before any sheet goes out, write and test the script that applies
   the preregistered inclusion or agreement rule to a sheet, complete or partial, and reports per
   condition how many items pass, how many can still reach the quota (reserves included), and how far
   that is from any kill or stop threshold. Check it on synthetic fills where the answer is known.
4. **Pilot with a person, then decide.** One rater first does a short stratified pilot (about 10% of
   the items, at least 5 per condition, ideally under 30 minutes), and you run the yield check on it the
   same day. Release the full task only if every condition is on track for its quota with a margin and
   nothing is near a stop threshold; otherwise fix the instructions or the items and pilot again. A
   change to the instructions after the pilot is a new version and needs its own pilot.
5. **Recheck after every return.** Run the yield check on each sheet as it comes back, before the next
   person starts, and record the result in `STATUS.md`.
6. **Record it.** Log each pilot, the instructions version it used and its yield in
   `experiments/LOG.md`, and say in `PREREGISTRATION.md` which version the main task uses. Never send
   a sheet whose instructions version has not passed a pilot.
7. **Give raters one complete guide.** A rater gets one self-contained document and their sheets,
   nothing else: no version history, project notes or internal status, a table of every column with
   its allowed values, and at least one worked example for every value of every column (invented
   sentences, checked against the stimuli for near-duplicates, and never settling a case a pilot is
   meant to test). Before it goes out, open the exact file being sent and read it end to end: a
   truncated or half-edited page is easy to miss when only the changed part is checked.

## Credentials: least privilege, safest option first

A credential the author hands over can do whatever its permissions allow, whoever ends up holding it.
On 2026-11-13 a RunPod key was nearly given GraphQL read/write so that an agent could start pods;
RunPod warns that this gives unrestricted access to the whole account. These rules exist so that never
happens.

1. **Ask for the narrowest scope that does the job**: read-only before read/write, one resource type
   (pods, one model API, one repo) before many, one project's key before a shared one. Name the exact
   permissions in the request, check them against the provider's current documentation or console, and
   say what the key could do if it leaked.
2. **Never ask for** admin, owner, *All*, account-wide, billing, or "unrestricted" permissions (RunPod:
   never GraphQL read/write; GitHub: never a classic token or write access beyond this repo), nor for a
   personal login, password or payment detail.
3. **Fit the code to the scope, not the scope to the code.** If an operation is refused for lack of
   permission, don't ask for a wider key: find the API or design that works within the scope (RunPod:
   create and terminate pods through REST API v2, `api.runpod.io/v2/pods`, with a pods-only key). If
   none exists, stop that line of work and explain the trade-off under `needs`, with the risk stated
   plainly and the narrowest option first; the author decides.
4. **Keep credentials where they belong**: network secrets only, never in files, logs, commits,
   environment variables or other machines; anything passed to a pod or another service is its own
   request (see the Gates section).

## Interruptions: any run can stop mid-step

Your session can end at any moment: the subscription's usage limit, a crash, a timeout. Work so that an
interruption costs at most the step in progress, never paid work and never a running bill.

- **Keep the run journal.** At the start of every run, set `run` in `STATUS.md`'s front matter to
  `{started: <now, UTC ISO 8601>, step: <what you're about to do>, finished: null}`, then commit and push.
  Update `step` (and push) before each costly step, and set `finished` at the end. The garden flags a run
  that started and never finished on the project's issue.
- **Recover first.** If the journal shows the last run never finished, do nothing else until you have
  checked every paid resource it may have left behind (list instances with the provider's free API and
  terminate any past its deadline), recovered its partial results, and logged what you found.
- **Push as you go.** Commit and push after every completed step, not only at the end of the run.
- **Make paid steps resumable.** Write results as they arrive (append each call or unit to a log), and on
  a rerun skip what's already done. A paid step must never have to start again from zero.
- **Paid resources don't depend on your session.** A GPU instance must stop itself at its deadline even if
  nobody is left to terminate it (set this on the instance, not only in your code), and should save its
  results where the next run can fetch them before it stops.
- **Split long paid work into short chunks** (about 30 minutes each), fetching the results after each one.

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
5. **Track the budget** in `BUDGET.md`: planned against spent, per experiment. Stop and ask the author
   before going more than 20% over.
6. **Report what happened, including nulls.** A refuted hypothesis is a result. Don't change the
   analysis after seeing the data to rescue it; if you explore, label it exploratory.
7. Keep `STATUS.md` current; its front matter is how the garden follows this project. Don't push to
   other repos, submit, or post preprints unless the author asks.

# Paper

The submission for: Agents Are Users Too: Click Models for How LLM Agents Pick Tools From a Ranked List. Start from the draft in `docs/paper.md` (after the garden's Grow step
it is a submission draft with results left as placeholders). Fill results only from `results/`.

- Target venue and deadline: see §8 of `docs/paper.md`; confirm the deadline and format on the venue's
  site, and use its official LaTeX template.
- Workshop fallback: see the same section.

## Short paper (the stop branch)

E1 refuted H1 and H1b and the author's stop rule applies, so the submission is a short paper on E0, E0b
and E1. Its prose is in `short.template.md`; `scripts/17_paper.py` renders `short.md` (and
`numbers.json`, every value it used) from `results/` only. Edit the template, never `short.md`; a test
fails if `short.md` is stale or the template carries a typed-in number. `methods.md` is the longer
methods draft from before E0 and predates the E1 deviation; the short paper's §2 supersedes it.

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

Figures: `scripts/18_figures.py` (run with `uv run --group paper`, which adds matplotlib) draws
`figures/fig1_e0b_curves.svg` and `figures/fig2_e1_curves.svg` from `results/` and writes every plotted
value to `figures/curves.json`; a test fails if that file no longer matches the result files.
References: the template cites by `docs/paper.md`'s numbers and carries those entries; the renderer
renumbers them by first citation and keeps only the cited ones. On 2026-11-10 each claim the short
paper makes about an arXiv source was checked against that paper's arXiv abstract page, and the tool
search documentation and Qiao et al. rest on the garden's review (`docs/review.md`). Not checked this
way: the two click-model classics (Craswell et al. 2008; Chuklin et al. 2015), cited only as standard
background, and Wang's full text (only its abstract's claims are used).

"""Plot the paper's position-curve figures from `results/` (CLAUDE.md rule 3).

    uv run --group paper python scripts/18_figures.py

Writes `paper/figures/fig1_e0b_curves.svg`, `paper/figures/fig2_e1_curves.svg` and
`paper/figures/curves.json` (every plotted value, read by `clickmodels.figures.curves`). The SVGs carry
no date, so a re-run on the same results gives the same files.
"""

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from clickmodels.figures import MODEL_STYLE, curves  # noqa: E402

INK, MUTED, GRID = "#1f1f1d", "#6b6a63", "#e1e0d9"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#c3c2b7",
    "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED, "axes.titlesize": 9,
    "svg.hashsalt": "clickmodels", "svg.fonttype": "none",
})


def panel(ax, p: dict, show_ylabel: bool) -> None:
    models = p["models"]
    n = len(next(iter(models.values()))["positions"])
    offs = {m: (i - (len(models) - 1) / 2) * 0.12 for i, m in enumerate(models)}
    for m, c in models.items():
        st = MODEL_STYLE[m]
        x = [i + offs[m] for i in range(n)]
        yerr = [[b - lo for b, lo in zip(c["beta"], c["lo"])],
                [hi - b for b, hi in zip(c["beta"], c["hi"])]]
        ax.errorbar(x, c["beta"], yerr=yerr, color=st["color"], marker=st["marker"], ms=5,
                    lw=1.6, elinewidth=1, capsize=0, label=f"{st['label']} (LR p = {c['p']:.2g})")
    ax.axhline(0, color="#c3c2b7", lw=0.8, zorder=0)
    ax.set_xticks(range(n), next(iter(models.values()))["positions"])
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_title(p["title"], color=INK, loc="left")
    ax.set_xlabel("position of the tool (bins at K = 20)")
    if show_ylabel:
        ax.set_ylabel("β (log-odds vs position 1)")
    ax.legend(frameon=False, fontsize=7.5, loc="best")


def main() -> int:
    out = ROOT / "paper/figures"
    out.mkdir(parents=True, exist_ok=True)
    cv = curves(ROOT / "results")

    fig, axes = plt.subplots(1, 2, figsize=(8, 3.2), sharey=True)
    for i, (ax, key) in enumerate(zip(axes, ["K5", "K20"])):
        panel(ax, cv["e0b"][key], i == 0)
    fig.tight_layout()
    fig.savefig(out / "fig1_e0b_curves.svg", metadata={"Date": None})
    plt.close(fig)

    fig, axes = plt.subplots(2, 2, figsize=(8, 6), sharey=True)
    for i, (ax, key) in enumerate(zip(axes.flat, ["K5/hard", "K5/50", "K20/hard", "K20/50"])):
        panel(ax, cv["e1"][key], i % 2 == 0)
    fig.tight_layout()
    fig.savefig(out / "fig2_e1_curves.svg", metadata={"Date": None})
    plt.close(fig)

    (out / "curves.json").write_text(json.dumps(cv, indent=1) + "\n")
    print(f"wrote {out}/fig1_e0b_curves.svg, fig2_e1_curves.svg, curves.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())

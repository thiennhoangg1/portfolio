"""Figures for the EuroSAT abstention project page.

Reads the study's own outputs (results/summary.csv, results/curves_mean.npz) and rasterizes
paper/figures/examples.pdf to PNG (needs pypdfium2 in $PDF_PYTHON, default python3). Nothing is refit.

Usage (from the portfolio repo):
    EUROSAT_REPO=~/Documents/Projects/eurosat-abstention \
        $EUROSAT_REPO/.venv/bin/python scripts/figures/eurosat_figures.py
Writes PNGs to src/assets/projects/eurosat/.
"""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

import style
from style import ACCENT, BLUE, GRAY, INK, MUTED, plt

REPO = Path(os.environ.get("EUROSAT_REPO", Path.home() / "Documents/Projects/eurosat-abstention")).expanduser()
RES = REPO / "results"
SLUG = "eurosat"


def fig_shift() -> None:
    s = pd.read_csv(RES / "summary.csv")
    msp = s[s.method == "MSP"].set_index("cond")
    panels = [("noise", "Gaussian noise"), ("cloud", "Simulated cloud")]
    fig, axes = plt.subplots(1, 2, figsize=style.SIZE, sharey=True)
    fig.subplots_adjust(left=0.10, right=0.97, top=0.76, bottom=0.2, wspace=0.08)
    style.header(fig, "More noise, less abstention",
                 "MSP with a threshold frozen on clean data (10% abstention), mean of 3 replicates")
    x = np.arange(4)
    for ax, (shift, title) in zip(axes, panels):
        conds = ["clean"] + [f"{shift}-{k}" for k in (1, 2, 3)]
        abst = 100 * msp.loc[conds, "abstain_fixed_mean"].values
        acc = 100 * msp.loc[conds, "acc_mean"].values
        ax.plot(x, abst, color=ACCENT, marker="o", markersize=8, markeredgecolor=style.BG, markeredgewidth=1.5, zorder=3)
        ax.plot(x, acc, color=BLUE, marker="s", markersize=7, markeredgecolor=style.BG, markeredgewidth=1.5, zorder=3)
        for xi, (a, c) in enumerate(zip(abst, acc)):
            hi, lo = (a, c) if a >= c else (c, a)
            ax.annotate(f"{hi:.1f}", (xi, hi), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=9.5, color=INK)
            ax.annotate(f"{lo:.1f}", (xi, lo), xytext=(0, -17), textcoords="offset points", ha="center", fontsize=9.5, color=INK)
        ax.set_xticks(x)
        ax.set_xticklabels(["clean", "sev 1", "sev 2", "sev 3"])
        ax.set_xlim(-0.35, 3.35)
        ax.set_ylim(-8, 115)
        ax.set_title(title, fontsize=12)
    axes[0].set_ylabel("Percent of test images")
    axes[0].plot([], [], color=ACCENT, marker="o", label="Abstention rate")
    axes[0].plot([], [], color=BLUE, marker="s", label="Accuracy")
    axes[1].plot([], [], color=ACCENT, marker="o", label="Abstention rate")
    axes[1].plot([], [], color=BLUE, marker="s", label="Accuracy")
    axes[1].legend(loc="center right", fontsize=10)
    style.footer(fig, "As noise grows the model is confidently wrong (predictions collapse onto 'Residential'), so it "
                      "abstains less. Cloud removes evidence instead, and abstention rises. 5,400 test images per condition.")
    style.save(fig, SLUG, "shift-abstention")


def fig_risk_coverage() -> None:
    c = np.load(RES / "curves_mean.npz")
    fig, ax = plt.subplots(figsize=style.SIZE)
    fig.subplots_adjust(left=0.11, right=0.84, top=0.80, bottom=0.17)
    style.header(fig, "Abstaining on clean data works",
                 "Risk–coverage: error on the images the model keeps, by share of images kept")
    for key, color, label in [("clean|MSP", ACCENT, "MSP"), ("clean|Ensemble", BLUE, "Ensemble")]:
        r = 100 * c[key]
        cov = 100 * np.arange(1, len(r) + 1) / len(r)
        ax.plot(cov, r, color=color, linewidth=2.2, zorder=3)
        ax.annotate(label, xy=(cov[-1], r[-1]), xytext=(6, 0), textcoords="offset points", va="center",
                    fontsize=10.5, color=INK, annotation_clip=False)
    msp = 100 * c["clean|MSP"]
    i90 = int(0.9 * len(msp)) - 1
    ax.axvline(90, color=GRAY, linestyle="--", linewidth=1, zorder=1)
    ax.annotate(f"90% kept: {msp[i90]:.2f}% error\n(vs {msp[-1]:.2f}% keeping all)", xy=(90, msp[i90]),
                xytext=(-12, 60), textcoords="offset points", ha="right", fontsize=10, color=INK,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    ax.set_xlim(50, 100)
    ax.set_ylim(0, 2.2)
    ax.set_xlabel("Coverage: share of test images answered (%)")
    ax.set_ylabel("Selective error (%)")
    ax.grid(axis="both", color=style.GRID)
    style.footer(fig, "EuroSAT RGB clean test set (5,400 images), mean curve over 3 replicates of ResNet-18.")
    style.save(fig, SLUG, "risk-coverage")


def examples_png() -> None:
    """Rasterize the paper's example-tiles figure with pypdfium2 (run in any Python that has it)."""
    out = style.ASSETS / SLUG / "examples.png"
    code = ("import pypdfium2 as p, sys; d = p.PdfDocument(sys.argv[1]); "
            "d[0].render(scale=5).to_pil().convert('RGB').save(sys.argv[2], optimize=True)")
    subprocess.run([os.environ.get("PDF_PYTHON", "python3"), "-c", code,
                    str(REPO / "paper/figures/examples.pdf"), str(out)], check=True)
    print(f"wrote {out}")


if __name__ == "__main__":
    style.apply()
    fig_shift()
    fig_risk_coverage()
    examples_png()

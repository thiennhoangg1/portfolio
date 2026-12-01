"""Shared matplotlib style so project figures match the site (src/styles/global.css).

Light "paper" palette: background --bg #fdf9f0, ink --fg #1d1a24, muted --fg-2 #57525e,
accent derived from --accent #ff6b4a (darkened slightly for contrast on paper).
Two categorical series max: ACCENT then BLUE (validated for CVD separation on the
paper surface). GRAY is only for reference marks (zero lines, baselines) and is always
paired with a dashed style and a direct label.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

BG = "#fdf9f0"
INK = "#1d1a24"
MUTED = "#57525e"
FAINT = "#8a8490"
GRID = "#e9e2d3"
ACCENT = "#e4573a"
BLUE = "#3a6ea5"
GRAY = FAINT

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "src" / "assets" / "projects"

# 4:3 matches the project cards (aspect-ratio: 4 / 3); dpi 200 gives 1600x1200 px (2x).
SIZE = (8, 6)
DPI = 200


def apply() -> None:
    plt.rcParams.update({
        "figure.facecolor": BG,
        "axes.facecolor": BG,
        "savefig.facecolor": BG,
        "font.family": ["Arial", "Helvetica", "DejaVu Sans"],
        "font.size": 12,
        "text.color": INK,
        "axes.labelcolor": MUTED,
        "axes.edgecolor": INK,
        "axes.linewidth": 1.0,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.titlepad": 10,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "xtick.labelsize": 10.5,
        "ytick.labelsize": 10.5,
        "legend.frameon": False,
        "legend.fontsize": 10.5,
        "lines.linewidth": 2,
    })


def header(fig, title: str, subtitle: str) -> None:
    """Figure-level title + one-line subtitle, left aligned like the site's headings."""
    fig.text(0.035, 0.955, title, fontsize=17, fontweight="bold", color=INK, va="top")
    fig.text(0.035, 0.905, subtitle, fontsize=11, color=MUTED, va="top")


def footer(fig, text: str) -> None:
    import textwrap
    fig.text(0.035, 0.022, "\n".join(textwrap.wrap(text, 135)), fontsize=8.5, color=MUTED,
             va="bottom", linespacing=1.4)


def save(fig, slug: str, name: str) -> Path:
    out = ASSETS / slug / f"{name}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=DPI)
    plt.close(fig)
    print(f"wrote {out.relative_to(ROOT)}")
    return out

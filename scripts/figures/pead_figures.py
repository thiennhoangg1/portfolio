"""Figures for the Post-Earnings Drift Event Study project page.

Reads the study's own outputs (results/*.csv, results/*.json) and, for the error bars,
the processed event table (data/events_processed.parquet, local only). Nothing is refit.

Usage (from the portfolio repo):
    PEAD_REPO=~/Documents/Projects/pead-event-study \
        $PEAD_REPO/.venv/bin/python scripts/figures/pead_figures.py
Writes PNGs to src/assets/projects/pead/.
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

import numpy as np
import pandas as pd

import style
from style import ACCENT, BLUE, GRAY, INK, MUTED, plt

REPO = Path(os.environ.get("PEAD_REPO", Path.home() / "Documents/Projects/pead-event-study")).expanduser()
RES = REPO / "results"
SLUG = "pead"
WINSOR = 0.005  # same as scripts/run_study.py


def newey_west_se(x: np.ndarray, lags: int) -> float:
    """HAC standard error of the mean (Bartlett kernel), as in pead/stats.py."""
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = len(x)
    u = x - x.mean()
    s = u @ u / n
    for L in range(1, min(lags, n - 1) + 1):
        s += 2.0 * (1.0 - L / (lags + 1.0)) * (u[L:] @ u[:-L]) / n
    return math.sqrt(max(s, 0.0) / n)


def decile_errorbars(sig: str) -> pd.DataFrame:
    """Event-mean CAR[+1,+20] per decile (matches the CSV) and a weekly Newey-West SE."""
    ev = pd.read_parquet(REPO / "data" / "events_processed.parquet", columns=["date0", "car_1_20", sig])
    lo, hi = ev["car_1_20"].quantile([WINSOR, 1 - WINSOR])
    ev["car"] = ev["car_1_20"].clip(lo, hi)
    ev["wk"] = pd.to_datetime(ev["date0"]).dt.to_period("W")
    rows = []
    for d in range(1, 11):
        g = ev[ev[sig] == d].dropna(subset=["car"])
        weekly = g.groupby("wk")["car"].mean().sort_index().values
        rows.append({"decile": d, "mean": 100 * g["car"].mean(), "se": 100 * newey_west_se(weekly, 4)})
    return pd.DataFrame(rows)


def fig_car_by_decile() -> None:
    panels = [("dec_ear", "Sorted on announcement-day return", ACCENT),
              ("dec_sur", "Sorted on EPS surprise", BLUE)]
    fig, axes = plt.subplots(1, 2, figsize=style.SIZE, sharey=True)
    fig.subplots_adjust(left=0.11, right=0.98, top=0.78, bottom=0.2, wspace=0.08)
    style.header(fig, "Drift after earnings, by surprise decile",
                 "Mean abnormal return over the 20 trading days after the announcement (CAR[+1,+20])")
    for ax, (sig, title, color) in zip(axes, panels):
        table = pd.read_csv(RES / f"car_by_decile_{sig}.csv")
        eb = decile_errorbars(sig)
        csv_mean = table.loc[table["decile"] != "D10-D1", "CAR[+1,+20] %"].astype(float).values
        assert np.allclose(eb["mean"].values, csv_mean, atol=1e-9), "event means drifted from results CSV"
        x = eb["decile"].values
        ax.bar(x, eb["mean"], width=0.72, color=color, linewidth=0, zorder=2)
        ax.errorbar(x, eb["mean"], yerr=1.96 * eb["se"], fmt="none", ecolor=INK, elinewidth=1.2,
                    capsize=3, zorder=3)
        ax.axhline(0, color=INK, linewidth=1, zorder=1)
        ax.set_xticks(x)
        ax.set_xticklabels([str(i) for i in x])
        ax.set_xlabel("Decile (1 = worst news, 10 = best news)")
        ax.set_title(title, fontsize=12)
        spread = table.loc[table["decile"] == "D10-D1"].iloc[0]
        left = sig == "dec_ear"
        ax.text(0.03 if left else 0.97, 0.97,
                f"D10 − D1: {float(spread['CAR[+1,+20] %']):+.2f}%\n"
                f"t naive {float(spread['t_naive[20]']):.1f} → Newey-West {float(spread['t_NW_weekly[20]']):.1f}",
                transform=ax.transAxes, fontsize=10, color=INK, va="top", ha="left" if left else "right",
                bbox=dict(boxstyle="round,pad=0.4", fc=style.BG, ec=GRAY, lw=0.8))
    axes[0].set_ylabel("CAR[+1,+20] (%)")
    axes[0].set_ylim(-0.95, 1.35)
    axes[0].yaxis.set_major_locator(plt.MultipleLocator(0.25))
    axes[0].yaxis.set_major_formatter(lambda v, _: f"{v:+.2f}" if abs(v) > 1e-9 else "0")
    style.footer(fig, "64,238 events, 897 S&P 500/400 stocks, 2005–2026. Whiskers: ±1.96 Newey-West standard "
                      "errors on weekly-averaged CARs. Walk-forward decile breakpoints.")
    style.save(fig, SLUG, "car-by-decile")


def fig_cumulative() -> None:
    daily = pd.read_csv(RES / "daily_dec_ear.csv", parse_dates=["Date"]).set_index("Date")
    first = daily.index[np.argmax(daily["turnover"].values > 0)]
    daily = daily.loc[first:]
    bt = pd.read_csv(RES / "backtest_dec_ear_2005-10-24_2026-11-27.csv").set_index("cost_bp")

    fig, ax = plt.subplots(figsize=style.SIZE)
    fig.subplots_adjust(left=0.10, right=0.84, top=0.80, bottom=0.15)
    style.header(fig, "Long-short drift portfolio, after trading costs",
                 "Growth of $1: long top decile, short bottom decile, held days +1 to +20, rebalanced daily")
    shades = {0: ACCENT, 5: "#b9806f", 10: "#9a8f95", 20: BLUE}
    for bp, color in shades.items():
        net = daily["gross"].values - daily["turnover"].values * bp / 1e4
        eq = np.cumprod(1 + net)
        assert abs((eq[-1] - 1) - bt.loc[bp, "total_return"]) < 1e-6, "equity curve does not match backtest CSV"
        ax.plot(daily.index, eq, color=color, linewidth=2 if bp in (0, 20) else 1.6, zorder=3)
        ax.annotate(f"{bp} bp  (Sharpe {bt.loc[bp, 'sharpe']:+.2f})", xy=(daily.index[-1], eq[-1]),
                    xytext=(6, 0), textcoords="offset points", va="center", fontsize=10, color=INK,
                    annotation_clip=False)
    ax.set_yscale("log")
    ax.axhline(1, color=GRAY, linewidth=1, linestyle="--", zorder=1)
    ax.set_yticks([0.03, 0.1, 0.3, 1, 3])
    ax.set_yticklabels(["$0.03", "$0.10", "$0.30", "$1", "$3"])
    ax.set_ylabel("Value of $1 (log scale)")
    ax.text(0.02, 0.04, f"Break-even ≈ {bt['breakeven_bp'].iloc[0]:.0f} bp one-way · "
                        f"turnover ≈ {bt['ann_turnover'].iloc[0]:.0f}× per year",
            transform=ax.transAxes, fontsize=10.5, color=INK)
    style.footer(fig, "Signal: announcement-day abnormal return AR[-1,0]. Cost = one-way cost in basis points × "
                      "daily turnover. Survivorship-biased universe (today's index members).")
    style.save(fig, SLUG, "long-short-costs")


def fig_benchmark() -> None:
    b = json.loads((RES / "benchmark.json").read_text())
    t = b["timings"]
    rows = [("Pure Python loop", t["python_loop"]["median_s"], GRAY),
            ("NumPy (vectorized)", t["numpy"]["median_s"], BLUE),
            ("C++17, 1 thread", t["cpp_1thread"]["median_s"], ACCENT),
            ("C++17, 10 threads", t["cpp_10threads"]["median_s"], ACCENT)]
    np_s = t["numpy"]["median_s"]
    fig, ax = plt.subplots(figsize=style.SIZE)
    fig.subplots_adjust(left=0.27, right=0.95, top=0.78, bottom=0.17)
    style.header(fig, "Abnormal-return kernel: C++ vs NumPy vs Python",
                 f"Median time to fit {b['n_events']:,} market models and their 22-day AR paths")
    y = np.arange(len(rows))[::-1]
    ms = [r[1] * 1000 for r in rows]
    ax.barh(y, ms, height=0.62, color=[r[2] for r in rows], linewidth=0, zorder=2)
    for yi, (name, sec, _), v in zip(y, rows, ms):
        rel = np_s / sec
        note = "baseline" if name.startswith("NumPy") else (f"{rel:.1f}× NumPy" if rel >= 1 else f"{1/rel:.1f}× slower")
        ax.text(v * 1.08, yi, f"{v:,.1f} ms  ·  {note}", va="center", fontsize=10.5, color=INK)
    ax.set_xscale("log")
    ax.set_xlim(2, 20000)
    ax.set_yticks(y)
    ax.set_yticklabels([r[0] for r in rows], fontsize=11.5, color=INK)
    ax.set_xlabel("Median wall time (ms, log scale, lower is better)")
    ax.grid(axis="x", color=style.GRID)
    ax.grid(axis="y", visible=False)
    p = json.loads((RES / "placebo.json").read_text())
    style.footer(fig, f"Apple M5, {b['cpu_count']} cores; {b['matrix_shape'][0]:,} days × {b['matrix_shape'][1]} stocks. "
                      f"Max difference from NumPy 7.5e-15. 200-rep placebo test: {p['timing_s']['numpy']:.1f} s (NumPy) → "
                      f"{p['timing_s']['cpp_10threads']:.1f} s (C++, 10 threads).")
    style.save(fig, SLUG, "kernel-benchmark")


def cover_art() -> None:
    """Card/page cover: an axis-free render of the REAL long-short equity curves (0/5/10/20 bp)."""
    daily = pd.read_csv(RES / "daily_dec_ear.csv", parse_dates=["Date"]).set_index("Date")
    daily = daily.loc[daily.index[np.argmax(daily["turnover"].values > 0)]:]
    fig = plt.figure(figsize=style.SIZE)
    ax = fig.add_axes([0, 0, 1, 0.70])
    ax.set_axis_off()
    shades = [(0, ACCENT, 1.0), (5, "#ffd84d", 1.0), (10, "#8cc8ff", 1.0), (20, "#3a6ea5", 1.0)]
    t = np.arange(len(daily))
    curves = {bp: np.log(np.cumprod(1 + daily["gross"].values - daily["turnover"].values * bp / 1e4)) for bp, _, _ in shades}
    floor = min(c.min() for c in curves.values()) - 0.4
    for bp, color, a in shades:
        c = curves[bp]
        ax.fill_between(t, floor, c, color=color, alpha=a, linewidth=0)
        ax.plot(t, c, color=INK, linewidth=1.4)
    ax.set_xlim(0, len(t) - 1)
    ax.set_ylim(floor, max(c.max() for c in curves.values()) + 0.25)
    fig.text(0.05, 0.93, "RESEARCH · QUANT FINANCE", fontsize=10, color=MUTED, family="monospace", va="top")
    fig.text(0.05, 0.87, "Post-earnings drift", fontsize=34, fontweight="bold", color=INK, va="top")
    fig.text(0.05, 0.79, "64,238 earnings events · C++ kernel · honest t-stats", fontsize=12, color=MUTED, va="top")
    fig.text(0.95, 0.035, "Long-short equity curves, 2005–2026, at 0 / 5 / 10 / 20 bp costs (log scale, real data)",
             ha="right", fontsize=8, color="#fdf9f0")
    style.save(fig, SLUG, "cover-art")


if __name__ == "__main__":
    style.apply()
    fig_car_by_decile()
    fig_cumulative()
    fig_benchmark()
    cover_art()

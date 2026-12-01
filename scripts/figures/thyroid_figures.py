"""Figures for the Thyroid Clinical Risk Service project page.

MIMIC-III / MIMIC-IV are under the PhysioNet credentialed DUA, so this script only ever
plots aggregates: ROC curves resampled onto a fixed false-positive-rate grid, and
reliability bins that are dropped if they hold fewer than MIN_CELL events. No per-patient
rows, counts, or model outputs are written anywhere; only the PNGs leave the private repo.
The scoring mirrors thyroid-cds/scripts/measure_metrics.py (saved model, no retraining).

Usage (from the portfolio repo):
    THYROID_REPO=~/Documents/Projects/thyroid-cds \
        $THYROID_REPO/.venv/bin/python scripts/figures/thyroid_figures.py
Writes PNGs to src/assets/projects/thyroid/.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np

import style
from style import ACCENT, BLUE, GRAY, INK, MUTED, plt

REPO = Path(os.environ.get("THYROID_REPO", Path.home() / "Documents/Projects/thyroid-cds")).expanduser()
PROCESSED = REPO / "data" / "processed"
RES = PROCESSED / "results"
SLUG = "thyroid"
MIN_CELL = 30  # never draw a reliability bin built from fewer events than this


def scored_sets() -> dict:
    """Score the MIMIC-III held-out split and the MIMIC-IV 2013+ set with the saved model."""
    import polars as pl
    from xgboost import XGBClassifier
    from thyroid_cds.train import arm2_dataset, matrix
    from thyroid_cds.validate import MIMIC3_LAST_YEAR, earliest_real_year

    meta = json.loads((RES / "model" / "arm2_meta.json").read_text())
    xgb = XGBClassifier()
    xgb.load_model(RES / "model" / "arm2_xgb.json")

    def score(df):
        raw = xgb.predict_proba(matrix(df, meta["features"]))[:, 1]
        return {"y": df["y"].to_numpy().astype(int), "raw": raw,
                "iso": np.interp(raw, meta["isotonic_x"], meta["isotonic_y"]),
                "rule": df["rule_flag"].to_numpy().astype(float)}

    df = arm2_dataset(pl.read_parquet(PROCESSED / "arm2_events.parquet"))
    test = df.filter(pl.col("split") == "calibration")
    ext_dir = PROCESSED / "mimic4"
    patients = pl.read_parquet(ext_dir / "extracts" / "patients.parquet")
    a2 = earliest_real_year(pl.read_parquet(ext_dir / "arm2_events.parquet"), patients)
    ext = arm2_dataset(a2.filter(pl.col("earliest_year") > MIMIC3_LAST_YEAR))
    return {"heldout": score(test), "external": score(ext)}


def roc_on_grid(y, p, grid):
    from sklearn.metrics import roc_auc_score, roc_curve
    fpr, tpr, _ = roc_curve(y, p)
    return np.interp(grid, fpr, tpr), roc_auc_score(y, p)


def fig_roc(sets: dict, extra: dict) -> None:
    grid = np.linspace(0, 1, 101)
    panels = [("heldout", "MIMIC-III held-out test", "mimic3_heldout_test"),
              ("external", "MIMIC-IV external (2013+)", "mimic4_external_2013plus")]
    fig, axes = plt.subplots(1, 2, figsize=style.SIZE, sharey=True)
    fig.subplots_adjust(left=0.10, right=0.98, top=0.78, bottom=0.22, wspace=0.08)
    style.header(fig, "Predicting an out-of-range follow-up TSH",
                 "ROC curves: calibrated XGBoost vs the guideline rule (flag if current TSH is out of range)")
    for ax, (key, title, mkey) in zip(axes, panels):
        s = sets[key]
        tpr_m, auc_m = roc_on_grid(s["y"], s["iso"], grid)
        tpr_r, auc_r = roc_on_grid(s["y"], s["rule"], grid)
        boot = extra[mkey]["bootstrap_isotonic_vs_rule_patient"]
        assert abs(auc_m - boot["model_auroc"]) < 1e-9 and abs(auc_r - boot["rule_auroc"]) < 1e-9
        ax.plot([0, 1], [0, 1], color=GRAY, linestyle="--", linewidth=1, zorder=1)
        ax.plot(grid, tpr_r, color=BLUE, linewidth=2, zorder=2)
        ax.plot(grid, tpr_m, color=ACCENT, linewidth=2.4, zorder=3)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1.02)
        ax.set_aspect("equal")
        ax.grid(axis="both", color=style.GRID)
        ax.set_title(title, fontsize=12)
        ax.set_xlabel("False positive rate")
        lo, hi = boot["difference_ci95"]
        ax.text(0.97, 0.05,
                f"Model AUROC {auc_m:.3f}\nGuideline AUROC {auc_r:.3f}\nGain 95% CI +{lo:.3f} to +{hi:.3f}",
                transform=ax.transAxes, ha="right", va="bottom", fontsize=10, color=INK, linespacing=1.4,
                bbox=dict(boxstyle="round,pad=0.4", fc=style.BG, ec=GRAY, lw=0.8))
    axes[0].set_ylabel("True positive rate")
    axes[0].plot([], [], color=ACCENT, linewidth=2.4, label="XGBoost + isotonic")
    axes[0].plot([], [], color=BLUE, linewidth=2, label="Guideline rule")
    axes[0].legend(loc="upper left", fontsize=10)
    style.footer(fig, "Patient-grouped split (0 patients in both train and test). External set: 25,282 events from "
                      "MIMIC-IV. Gain CI from a 1,000-resample paired bootstrap over patients. Curves resampled "
                      "to a fixed grid; aggregate only.")
    style.save(fig, SLUG, "roc")


def reliability(y, p, n_bins=10):
    bins = np.clip((p * n_bins).astype(int), 0, n_bins - 1)
    pts = []
    for b in range(n_bins):
        m = bins == b
        if m.sum() >= MIN_CELL:
            pts.append((p[m].mean(), y[m].mean()))
    return np.array(pts)


def fig_calibration(sets: dict, extra: dict) -> None:
    s = sets["external"]
    cal = extra["mimic4_external_2013plus"]["calibration"]
    fig, ax = plt.subplots(figsize=style.SIZE)
    fig.subplots_adjust(left=0.24, right=0.86, top=0.80, bottom=0.17)
    style.header(fig, "Calibration on the external MIMIC-IV set",
                 "Predicted risk vs observed rate of an out-of-range follow-up TSH, 10 equal-width bins")
    ax.plot([0, 1], [0, 1], color=GRAY, linestyle="--", linewidth=1, zorder=1)
    ax.text(0.83, 0.86, "perfect", rotation=45, color=MUTED, fontsize=9.5, ha="center", va="center")
    for key, color, label, ece in [("raw", BLUE, "Before calibration", cal["ece_10bin_uncalibrated"]),
                                   ("iso", ACCENT, "After isotonic", cal["ece_10bin_isotonic"])]:
        pts = reliability(s["y"], s[key])
        ax.plot(pts[:, 0], pts[:, 1], color=color, marker="o", markersize=7, linewidth=2,
                markeredgecolor=style.BG, markeredgewidth=1.5, zorder=3, label=f"{label} (ECE {ece:.3f})")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_aspect("equal")
    ax.grid(axis="both", color=style.GRID)
    ax.set_xlabel("Mean predicted risk")
    ax.set_ylabel("Observed rate")
    ax.legend(loc="upper left", fontsize=10.5)
    style.footer(fig, f"Model trained and calibrated on MIMIC-III only. Bins with fewer than {MIN_CELL} events "
                      "are not drawn. ECE = expected calibration error.")
    style.save(fig, SLUG, "calibration")


def fig_latency() -> None:
    lt = json.loads((RES / "loadtest.json").read_text())
    runs = [("Sync endpoints\n(threadpool)", lt["load_native_2"]),
            ("Async endpoints", lt["load_async_10k"]),
            ("Async, in Docker", lt["load_docker_0"])]
    fig, ax = plt.subplots(figsize=style.SIZE)
    fig.subplots_adjust(left=0.10, right=0.97, top=0.78, bottom=0.2)
    style.header(fig, "Risk API under load, one uvicorn worker",
                 "Latency percentiles for POST /predict at 20 concurrent clients (synthetic payloads)")
    x = np.arange(len(runs))
    w = 0.25
    for i, (pct, color) in enumerate([("p50_ms", ACCENT), ("p95_ms", BLUE), ("p99_ms", GRAY)]):
        vals = [r[pct] for _, r in runs]
        bars = ax.bar(x + (i - 1) * w, vals, width=w - 0.03, color=color, linewidth=0, zorder=2,
                      label=pct.split("_")[0])
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 6, f"{v:.0f}", ha="center", va="bottom",
                    fontsize=9.5, color=INK)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{name}\n{r['throughput_rps']:.0f} req/s · {r['requests']:,} requests"
                        for name, r in runs], fontsize=10.5, color=INK)
    ax.set_ylabel("Latency (ms, lower is better)")
    ax.legend(loc="upper right", ncols=3)
    ax.set_ylim(0, max(r["p99_ms"] for _, r in runs) * 1.18)
    style.footer(fig, f"{lt['host']}. 0 errors in every run. Docker run has access logging on.")
    style.save(fig, SLUG, "latency")


if __name__ == "__main__":
    style.apply()
    extra = json.loads((RES / "extra_metrics.json").read_text())
    sets = scored_sets()
    fig_roc(sets, extra)
    fig_calibration(sets, extra)
    fig_latency()

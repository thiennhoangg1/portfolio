---
title: Post-Earnings Drift Event Study & C++ Kernel
tagline: Do stocks keep drifting after earnings surprises? A 21-year event study with honest statistics, and a C++ kernel to run it fast.
year: "2026"
role: Solo researcher & developer
stack: [Python, C++17, pybind11, NumPy, pandas]
kind: side
order: 2
areas: [quant, software]
featured: true
impact: "64,238 earnings events tested; the drift doesn't survive honest t-stats or trading costs"
cover: ../../assets/projects/pead/cover-art.png
coverCaption: "Artistic render of real data: the long-short equity curves at 0, 5, 10 and 20 bp of trading cost, 2005–2026."
coverAlt: "Layered area art of the strategy's real equity curves at four cost levels, falling further as costs rise"
gallery:
  - src: ../../assets/projects/pead/car-by-decile.png
    caption: "Drift by surprise decile, with Newey-West error bars. The announcement-return spread is +0.50% (t 3.0 naive, 1.1 Newey-West); the EPS sort shows no drift."
  - src: ../../assets/projects/pead/long-short-costs.png
    caption: "Growth of $1 in the long-short portfolio at 0, 5, 10 and 20 bp of trading cost. It breaks even around 6 bp."
  - src: ../../assets/projects/pead/kernel-benchmark.png
    caption: "The C++ kernel against NumPy and a pure-Python loop on the same 5,510-day × 901-stock return matrix."
---

Post-earnings-announcement drift is one of the oldest anomalies in finance: stocks with good earnings news are supposed to keep rising for weeks, and stocks with bad news keep falling. I tested whether that still holds in large US stocks, and whether you could trade it.

**Short answer: mostly no.** This is a careful null result, and I think that's the interesting part.

## The study

- **Data:** 64,238 earnings announcements from 897 S&P 500 and S&P 400 stocks, 2005 to 2026, about 4.3M stock-days of prices.
- **Abnormal returns:** a market model fit for every event on a window that ends 30 trading days before the announcement, so the event never leaks into its own baseline.
- **No look-ahead:** each event is sorted into a decile using only events from the trailing year (walk-forward breakpoints), and unit tests check that the backtest can never earn the announcement-day move.
- **Honest t-stats:** earnings dates cluster, so hundreds of correlated events land in the same week. I average returns by calendar week and use Newey-West standard errors, instead of pretending every event is independent.

## What I found

- **Announcement-return signal:** the top decile beats the bottom by **+0.50%** over the next 20 trading days. The naive t-stat is 3.0, but with weekly Newey-West errors it drops to **1.1**. A placebo test that re-dates every event at random gives **p = 0.035**, so the spread is unlikely to be pure chance, though part of it is a composition effect.
- **EPS-surprise signal:** sorting on the analyst-estimate surprise shows **no drift at all**.
- **Trading it:** the long-short portfolio has a gross Sharpe of **0.37**, turns over about **111×** a year, and breaks even at roughly **6 bp** of one-way cost. Realistic costs wipe it out.

## The C++ kernel

The placebo test refits every market model hundreds of times, so I rewrote the abnormal-return kernel in C++17 with pybind11. It releases the GIL and splits events across threads, and tests check it matches NumPy to floating-point precision.

- **5.4×** faster than NumPy on one thread, **26×** on 10 threads, and **244×** faster than pure Python.
- The full placebo run went from **44.6 s to 1.8 s**.
- 16 tests cover the timing rules, the look-ahead guards, and the C++/NumPy match.

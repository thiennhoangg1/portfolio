---
title: Cafe Mochi Restaurant Platform
tagline: The POS, payroll, inventory, and staff tools a 25+ person restaurant runs on every day.
year: "2026"
role: Solo developer
stack: [Electron, React, TypeScript, Vite, Python, Next.js, PostgreSQL, SQLite]
kind: work
areas: [software]
order: 1
featured: true
impact: "Runs ~$10K in daily sales and replaced hours of manual payroll with ~10-minute runs"
cover: ../../assets/projects/pos/cover.png
coverAlt: "The POS floor plan with two seated tables, and the three kitchen tickets one order prints: kitchen, sushi bar and server station"
coverCaption: "The floor plan, and the three tickets one order prints for the kitchen, sushi bar and server station. Demo data."
gallery:
  - src: ../../assets/projects/pos/order-screen.png
    caption: "POS: the order screen, with menu categories on the left and the open check on the right. Demo data."
  - src: ../../assets/projects/pos/architecture-diagram.png
    caption: "Diagram: how the POS stations, printers and updates connect on the restaurant LAN."
  - src: ../../assets/projects/pos/kitchen-tickets.png
    caption: "POS: sending an order splits it into tickets for the kitchen, sushi bar and server station (on-screen preview). Demo data."
  - src: ../../assets/projects/pos/split-check.png
    caption: "POS: paying a check, split three ways. Demo data."
  - src: ../../assets/projects/pos/floor-plan.png
    caption: "POS: the floor plan, with seated tables and open checks. Demo data."
  - src: ../../assets/projects/pos/staff-permissions.png
    caption: "POS: staff accounts with role-based permissions. Demo accounts."
  - src: ../../assets/projects/pos/tip-closeout.png
    caption: "Tip closeout: the same closeout math in the POS Tips screen. Demo staff and demo numbers."
  - src: ../../assets/projects/tools/payroll-preview.png
    caption: "Payroll engine: previewing a payroll run for a demo company and demo employees."
  - src: ../../assets/projects/tools/hours-report.png
    caption: "Hours calculator: weekly overtime report from the project's sample timesheet (demo names and hours)."
---

I help manage Cafe Mochi, a restaurant with 25+ staff, and I built the software it runs on. It's five pieces that grew out of real problems on the floor and in the back office.

Every screenshot here comes from the apps running with demo staff, demo orders and sample data, not real restaurant records.

## Point of sale and kiosk

A touchscreen POS (Electron, React, TypeScript) on the computers behind the counter. It runs entirely on the restaurant LAN with no cloud dependency and handles about $10K in sales a day.

- **Orders:** ring in orders on either touchscreen; each ticket routes to the right one of 3 kitchen printers (kitchen, sushi bar, server station). Checks handle tax, discounts, voids, split checks, cash, and receipts.
- **Staff:** 9 permissions and 4 role presets with per-person overrides. A PIN time clock and overtime timesheets are built but currently disabled.
- **Built for fingers:** large buttons, an on-screen number pad for money, and an on-screen keyboard for names.

### How it works

- **Topology:** Electron 38, React 19, TypeScript and Vite. One main station holds the data and assigns ticket numbers; client touchscreens connect to it.
- **Sync and discovery:** stations find each other by UDP broadcast and pair with a 6-digit code. Clients send changes as HTTP patch upserts, and the main station pushes updates back over Server-Sent Events, with a heartbeat and automatic reconnect.
- **Printing:** a hand-written ESC/POS encoder over raw TCP port 9100 (bold and double-size text, word wrap, partial cut). Tickets route by item, then category, then the kitchen default. USB printers fall back to silent Windows printing.
- **Durability:** crash-safe atomic writes (temp file, then rename), debounced to 200 ms; 60-day rolling backups; orders older than 14 days move to monthly archives.
- **Money:** every amount is integer cents, with a single tax rounding on the discounted subtotal.
- **Updates:** electron-updater installs new versions from GitHub Releases with sha512 verification, applied on quit. Releases 1.3.0 through 1.5.1 have shipped this way.
- **Hardening:** context isolation, sandboxing and kiosk mode, and at least one admin account is always kept.
- **Size:** about 3,800 lines across 59 React components and 13 views.

## Payroll engine

A Python payroll engine for federal and Missouri withholding that turned hours of manual biweekly payroll into a ~10-minute run.

- Uses Python's `Decimal` with the IRS Pub 15-T annualized percentage method, the Missouri DOR formula, and the FICA, FUTA and SUI wage caps.
- Previews every paycheck before saving, and produces 941, 940, MO-941 and W-2 totals.
- 23 tests. It computes 1,000 synthetic paychecks in about 32 ms.

## Hours and overtime calculator

A local web app and command-line tool (Python, SQLite) for daily and weekly overtime math.

- Imports punches from the point-of-sale's PDF labor reports.
- Optionally reads punches from a photo of a paper time card through the Claude API, with schema-validated JSON, for review before saving.
- 17 tests.

## Inventory tracker

A computer-vision inventory tracker that counts the produce and beer on hand, so staff can check stock and plan orders without counting by hand.

## Tip closeout

The nightly tip closeout as a Next.js + PostgreSQL web app (Drizzle, Better Auth), with an iPhone app built with Capacitor. Cooks get 12% and servers split the other 88% evenly per shift; every closeout is saved and rolled up per person for each pay period. The same math later went into the POS.

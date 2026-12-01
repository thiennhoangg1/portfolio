---
title: Missouri Payroll
tagline: A payroll engine for federal and Missouri withholding that turned hours of manual biweekly payroll into a ~10-minute run.
year: "2026"
role: Solo developer
stack: [Python, SQLite]
kind: side
order: 5.5
impact: "~10-minute biweekly payroll runs, backed by 23 unit tests"
cover: ../../assets/projects/tools/payroll-preview.png
coverAlt: "Run payroll screen previewing two demo paychecks with federal, Social Security, Medicare and Missouri withholding"
---

Biweekly payroll for the restaurant used to take hours by hand. I wrote a small payroll engine that does it in about ten minutes.

## What it does

- **Withholding:** federal income tax, Social Security, Medicare, and Missouri income tax for every paycheck.
- **Run payroll:** enter hours for the pay period, preview every paycheck, then save.
- **Paychecks and reports:** pay stubs plus the quarterly and yearly totals needed for the federal and Missouri tax forms.

## How it's built

Python's standard library and SQLite, running on one computer so pay data never leaves it. 23 unit tests cover the tax math and the app.

The screenshot uses a demo company and demo employees, not real payroll data.

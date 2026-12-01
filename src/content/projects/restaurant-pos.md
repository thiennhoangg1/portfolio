---
title: Cafe Mochi POS & Kiosk
tagline: A touchscreen point-of-sale, time clock, and payroll system for a working restaurant.
year: "2026"
role: Solo developer
stack: [Electron, React, TypeScript, Vite]
kind: side
order: 3
featured: true
impact: "Handles ~$10K in daily sales, offline-capable"
cover: ../../assets/projects/pos/order-screen.png
coverAlt: "The POS order screen: menu categories on the left, the open check for table 1 on the right"
gallery:
  - src: ../../assets/projects/pos/kitchen-tickets.png
    caption: "Sending an order splits it into tickets for the kitchen, sushi bar and server station (on-screen preview). Demo data."
  - src: ../../assets/projects/pos/split-check.png
    caption: "Paying a check, split three ways. Demo data."
  - src: ../../assets/projects/pos/floor-plan.png
    caption: "The floor plan, with seated tables and open checks. Demo data."
  - src: ../../assets/projects/pos/staff-permissions.png
    caption: "Staff accounts with role-based permissions. Demo accounts."
---

A Windows touchscreen app built for the restaurant I help manage, designed to run on the computers behind the counter all day. It works offline and handles about $10K in sales a day.

## What it does

- **Orders (POS):** servers ring in orders on either touchscreen, and each ticket prints at the right station: sushi bar, kitchen, or server station. Checks handle tax, discounts, voids, split checks, cash, and receipts.
- **Time clock:** every employee clocks in or out with a PIN and sees their hours for the week.
- **Tip closeout:** the nightly tip split, calculated per shift.
- **History & payroll:** a calendar of saved closeouts, plus payroll that combines tips with clocked hours and wages.
- **Timesheets:** a weekly hours grid with overtime flags; managers can fix missed punches and export a CSV.
- **Employees & permissions:** staff accounts, PINs, and role-based access.
- **Updates:** auto-updating installers.

## Design notes

Screenshots on this page come from the app running in a browser with demo staff and demo orders, not real restaurant data.

Everything is designed for fingers: large buttons, an on-screen number pad for money, and an on-screen keyboard for names. You don't need a physical keyboard or mouse.

"""Render the HTML/SVG illustrations and study covers in scripts/figures/illustrations to PNG.

Usage (from the portfolio repo; needs Python Playwright + a local Chrome):
    python3 scripts/figures/render_illustrations.py
"""
from __future__ import annotations

from pathlib import Path
from urllib.parse import urlencode

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
ILL = Path(__file__).resolve().parent / "illustrations"
ASSETS = ROOT / "src" / "assets" / "projects"

JOBS = [
    ("stave-pipeline.html", {}, "stave/pipeline-illustration.png"),
    ("cafe-mochi-architecture.html", {}, "pos/architecture-diagram.png"),
    ("og-default.html", {}, "../../../public/og.png"),
    ("tapcount.html", {}, "illustrations/tapcount.png"),
    ("game-prototypes.html", {}, "illustrations/game-prototypes.png"),
]

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True, args=["--allow-file-access-from-files"])
    page = browser.new_page(viewport={"width": 1240, "height": 700}, device_scale_factor=2)
    og = browser.new_page(viewport={"width": 1240, "height": 700}, device_scale_factor=1)
    for html, params, out in JOBS:
        url = (ILL / html).as_uri() + ("?" + urlencode(params) if params else "")
        pg = og if html.startswith("og-") else page
        pg.goto(url)
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(300)
        dest = ASSETS / out
        dest.parent.mkdir(parents=True, exist_ok=True)
        pg.locator("#art").screenshot(path=str(dest.resolve()))
        print("wrote", dest.resolve().relative_to(ROOT))
    browser.close()

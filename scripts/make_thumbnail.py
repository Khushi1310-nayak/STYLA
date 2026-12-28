"""Render STYLA's 1200x630 social/OG thumbnail from assets/thumbnail.html.

Usage: python scripts/make_thumbnail.py
Writes assets/styla-thumbnail.png and dist/styla-thumbnail.png.
"""

from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "assets" / "thumbnail.html"
OUT = ROOT / "assets" / "styla-thumbnail.png"
DIST = ROOT / "dist" / "styla-thumbnail.png"


def main() -> None:
    DIST.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        page.goto(HTML.as_uri(), wait_until="load")
        page.evaluate("document.fonts.ready")
        page.screenshot(path=str(OUT))
        browser.close()
    DIST.write_bytes(OUT.read_bytes())
    print(OUT)
    print(DIST)


if __name__ == "__main__":
    main()

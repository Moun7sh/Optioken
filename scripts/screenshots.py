"""Takes the screenshots in README.md from a running copy of the app.

    python -m scripts.screenshots http://localhost:8000

It needs Google Chrome.
"""

import sys
from pathlib import Path

from playwright.sync_api import Browser, sync_playwright

FOLDER = Path(__file__).parent.parent / "screens"


def take(browser: Browser, address: str) -> None:
    desktop = browser.new_page(
        viewport={"width": 1200, "height": 940}, device_scale_factor=1.5
    )
    desktop.goto(address, wait_until="networkidle")
    desktop.screenshot(path=FOLDER / "calculator.png")

    desktop.set_viewport_size({"width": 1200, "height": 1260})
    desktop.goto(f"{address}/r/example", wait_until="networkidle")
    desktop.screenshot(path=FOLDER / "report.png")
    desktop.locator(".workload-result").first.screenshot(path=FOLDER / "workload.png")

    phone = browser.new_page(
        viewport={"width": 390, "height": 844},
        device_scale_factor=2,
        color_scheme="dark",
    )
    phone.goto(f"{address}/r/example", wait_until="networkidle")
    phone.screenshot(path=FOLDER / "phone.png")

    (FOLDER / "preview.png").write_bytes(
        phone.request.get(f"{address}/image/example").body()
    )


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python -m scripts.screenshots ADDRESS")
    with sync_playwright() as playwright:
        take(playwright.chromium.launch(channel="chrome"), sys.argv[1].rstrip("/"))

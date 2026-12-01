from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from playwright.sync_api import sync_playwright

from tests.e2e import build_test_document, chromium_executable

ASSETS = ROOT / "assets"


def prepare(page) -> None:
    page.evaluate(
        """() => {
          const memory = new Map();
          Object.defineProperty(window, 'localStorage', {
            configurable: true,
            value: {
              getItem: key => memory.has(key) ? memory.get(key) : null,
              setItem: (key, value) => memory.set(key, String(value)),
              removeItem: key => memory.delete(key),
              clear: () => memory.clear()
            }
          });
        }"""
    )
    page.set_content(build_test_document(), wait_until="load")
    page.locator("#manifest-list .manifest-row").first.wait_for()
    page.evaluate("document.documentElement.dataset.rest = 'true'")


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            executable_path=chromium_executable(),
            args=["--no-sandbox", "--disable-gpu"],
        )

        desktop = browser.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
        prepare(desktop)
        desktop.screenshot(path=str(ASSETS / "solarium-preview-desktop.png"), animations="disabled")

        mobile = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
        prepare(mobile)
        mobile.screenshot(path=str(ASSETS / "solarium-preview-mobile.png"), animations="disabled")

        card = browser.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        prepare(card)
        card.screenshot(path=str(ASSETS / "solarium-social-card.png"), animations="disabled")

        browser.close()

    for name in (
        "solarium-preview-desktop.png",
        "solarium-preview-mobile.png",
        "solarium-social-card.png",
    ):
        path = ASSETS / name
        print(f"{path}: {path.stat().st_size} bytes")


if __name__ == "__main__":
    main()

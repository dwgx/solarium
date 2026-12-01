from __future__ import annotations

from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SCREENSHOT = ROOT / "dashboard-preview.png"
MOBILE_SCREENSHOT = ROOT / "dashboard-mobile.png"


def main() -> None:
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path="/usr/bin/chromium",
            headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--allow-file-access-from-files"],
        )
        page = browser.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
        console_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.set_content(html, wait_until="load")
        assert page.title() == "模型时代的失物清单｜Model Behavior Observatory"
        assert page.locator("#summary-cards .model-card").count() == 2
        assert page.locator("#case-table-body tr").count() == 40
        page.select_option("#status-filter", "fail")
        assert page.locator("#case-table-body tr").count() == 20
        page.select_option("#status-filter", "")
        page.set_input_files("#scored-file", str(ROOT / "results/balanced/scored.jsonl"))
        page.wait_for_timeout(300)
        assert page.locator("#summary-cards .model-card").count() == 1
        assert "100%" in page.locator("#summary-cards").inner_text()
        page.click("#reset-data")
        page.locator(".case-link").first.click()
        assert page.locator("#case-dialog").get_attribute("open") is not None
        page.click("#dialog-close")
        page.screenshot(path=str(SCREENSHOT), full_page=True)
        assert not console_errors, console_errors

        mobile = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
        mobile_errors = []
        mobile.on("console", lambda msg: mobile_errors.append(msg.text) if msg.type == "error" else None)
        mobile.set_content(html, wait_until="load")
        overflow = mobile.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth")
        assert overflow is False
        mobile.screenshot(path=str(MOBILE_SCREENSHOT), full_page=True)
        assert not mobile_errors, mobile_errors
        browser.close()


if __name__ == "__main__":
    main()

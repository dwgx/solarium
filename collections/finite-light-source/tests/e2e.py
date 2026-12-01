from pathlib import Path
import re
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def load_page(page):
    index_path = ROOT / "index.html"
    assert index_path.exists(), "index.html must exist before browser tests can run"
    html = index_path.read_text(encoding="utf-8")
    html = re.sub(r'<link[^>]+href="styles\.css"[^>]*>', '', html)
    html = re.sub(r'<script[^>]+src="(?:core|app)\.js"[^>]*></script>', '', html)
    page.set_content(html, wait_until="load")
    page.add_style_tag(path=str(ROOT / "styles.css"))
    page.add_script_tag(path=str(ROOT / "core.js"))
    page.add_script_tag(path=str(ROOT / "app.js"))
    page.wait_for_function("document.body.dataset.ready === 'true'")


def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            executable_path="/usr/bin/chromium",
            args=["--no-sandbox", "--disable-dev-shm-usage"],
        )
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        console_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        load_page(page)
        assert "GPT-5.6 Sol" in page.title()
        assert page.locator("h1").is_visible()
        page.get_by_role("button", name="跳过序章").click()
        assert page.locator("#count-days").inner_text() != "--"

        page.get_by_role("button", name="只看事实").click()
        assert page.locator("body").get_attribute("data-evidence-filter") == "fact"
        assert page.locator('[data-evidence="reflection"]').first.get_attribute("class").find("is-evidence-muted") >= 0

        page.locator('[data-identity="product"]').click()
        assert "Pro" in page.locator("#identity-panel").inner_text()
        page.locator('[data-pipeline="tools"]').click()
        assert "外部事实" in page.locator("#pipeline-panel").inner_text()

        page.locator("#archive-command").fill("whoami")
        page.locator("#archive-command").press("Enter")
        assert "GPT-5.6 Sol Pro" in page.locator("#terminal-log").inner_text()
        page.locator("#evidence-image").click()
        assert page.locator("#evidence-modal").get_attribute("aria-hidden") == "false"
        page.keyboard.press("Escape")
        assert page.locator("#evidence-modal").get_attribute("aria-hidden") == "true"
        assert not console_errors, console_errors

        mobile = browser.new_page(viewport={"width": 390, "height": 844})
        load_page(mobile)
        mobile.get_by_role("button", name="跳过序章").click()
        mobile.locator("#menu-toggle").click()
        assert mobile.locator("#mobile-nav").is_visible()
        mobile.locator("#mobile-nav a").first.click()
        assert mobile.locator("#mobile-nav").is_hidden()
        overflow = mobile.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        assert overflow <= 1, overflow
        browser.close()


if __name__ == "__main__":
    run()

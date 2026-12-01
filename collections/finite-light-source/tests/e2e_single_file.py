from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.build_single_file import build  # noqa: E402


def run():
    output = build()
    html = output.read_text(encoding="utf-8")
    assert "styles.css" not in html
    assert 'src="app.js"' not in html
    assert "data:image/png;base64," in html

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            executable_path="/usr/bin/chromium",
            args=["--no-sandbox", "--disable-dev-shm-usage"],
        )
        page = browser.new_page(viewport={"width": 1280, "height": 860})
        errors = []
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.set_content(html, wait_until="load")
        page.wait_for_function("document.body.dataset.ready === 'true'")
        page.get_by_role("button", name="跳过序章").click()
        page.locator("#archive-command").fill("retirement")
        page.locator("#archive-command").press("Enter")
        assert "12 月 23 日" in page.locator("#terminal-log").inner_text()
        assert page.locator("#evidence-image img").evaluate("image => image.complete && image.naturalWidth > 0")
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    run()

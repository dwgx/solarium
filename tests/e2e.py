from __future__ import annotations

import base64
import json
import os
import re
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def fallback_chromium_executable() -> str | None:
    """Return an explicit local fallback only when bundled Chromium cannot launch."""
    program_files_x86 = os.environ.get("PROGRAMFILES(X86)")
    program_files = os.environ.get("PROGRAMFILES")
    local_app_data = os.environ.get("LOCALAPPDATA")
    candidates = (
        str(Path(program_files_x86) / "Microsoft/Edge/Application/msedge.exe") if program_files_x86 else None,
        str(Path(program_files) / "Microsoft/Edge/Application/msedge.exe") if program_files else None,
        str(Path(local_app_data) / "Microsoft/Edge/Application/msedge.exe") if local_app_data else None,
        str(Path(program_files_x86) / "Google/Chrome/Application/chrome.exe") if program_files_x86 else None,
        str(Path(program_files) / "Google/Chrome/Application/chrome.exe") if program_files else None,
        str(Path(local_app_data) / "Google/Chrome/Application/chrome.exe") if local_app_data else None,
    )
    return next((str(path) for path in candidates if path and Path(path).is_file()), None)


def launch_chromium(playwright):
    """Prefer the Playwright-pinned browser; use a Windows browser only as fallback."""
    options = {"headless": True, "args": ["--no-sandbox", "--disable-gpu"]}
    try:
        return playwright.chromium.launch(**options)
    except Exception:
        executable = fallback_chromium_executable()
        if executable is None:
            raise
        return playwright.chromium.launch(executable_path=executable, **options)


def build_test_document() -> str:
    """Build an in-memory copy for environments whose Chromium policy blocks localhost.

    Static path integrity is tested separately by validate_site.py. This document exercises
    the same production HTML, CSS and JavaScript while stubbing only the local manifest fetch.
    """
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    css = (ROOT / "styles.css").read_text(encoding="utf-8")
    core = (ROOT / "src" / "core.js").read_text(encoding="utf-8").replace("export ", "")
    app = (ROOT / "app.js").read_text(encoding="utf-8")
    app = app.replace(
        "import { archiveState, buildConstellation, filterEntries, formatBytes } from './src/core.js';\n",
        "",
        1,
    )
    manifest = json.loads((ROOT / "data" / "artifacts.json").read_text(encoding="utf-8"))
    icon = base64.b64encode((ROOT / "assets" / "solarium-mark.svg").read_bytes()).decode("ascii")

    bootstrap = f"""
      const __SOLARIUM_MANIFEST__ = {json.dumps(manifest, ensure_ascii=False)};
      window.fetch = async () => new Response(JSON.stringify(__SOLARIUM_MANIFEST__), {{
        status: 200,
        headers: {{'Content-Type': 'application/json'}}
      }});
    """

    # The in-memory harness intentionally inlines production CSS and JS. Remove only
    # the production CSP from this synthetic document; real HTTP tests keep it active.
    html = re.sub(r'\s*<meta http-equiv="Content-Security-Policy"[^>]*>\n', "\n", html, count=1)
    html = html.replace('<link rel="manifest" href="manifest.webmanifest">', "")
    html = html.replace('<link rel="stylesheet" href="styles.css">', f"<style>{css}</style>")
    html = html.replace('assets/solarium-mark.svg', f"data:image/svg+xml;base64,{icon}")
    html = html.replace(
        '<script type="module" src="app.js"></script>',
        f"<script>{bootstrap}\n{core}\n{app}</script>",
    )
    return html


def assert_no_horizontal_overflow(page) -> None:
    metrics = page.evaluate(
        """() => ({
          body: document.body.scrollWidth,
          doc: document.documentElement.scrollWidth,
          viewport: document.documentElement.clientWidth
        })"""
    )
    assert max(metrics["body"], metrics["doc"]) <= metrics["viewport"] + 1, metrics


def prepare_page(browser, viewport: dict[str, int]):
    page = browser.new_page(viewport=viewport)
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
    errors: list[str] = []
    page.on("console", lambda message: errors.append(message.text) if message.type == "error" else None)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.set_content(build_test_document(), wait_until="load")
    page.locator("#manifest-list .manifest-row").first.wait_for()
    return page, errors


def main() -> None:
    with sync_playwright() as p:
        browser = launch_chromium(p)

        page, errors = prepare_page(browser, {"width": 1440, "height": 1000})
        assert page.title() == "SOLARIUM｜有限之光的数字档案"
        assert "有限的光，也可以留下可核验的轨迹" in page.locator("h1").inner_text()
        assert page.locator("#constellation").count() == 1
        assert page.locator(".archive-entry").count() >= 12
        assert page.locator("#manifest-list .manifest-row").count() >= 4

        page.fill("#archive-search", "温暖")
        visible = page.locator(".archive-entry:not([hidden])")
        assert visible.count() >= 1
        assert all(
            "温暖" in visible.nth(i).inner_text() or "truth" in visible.nth(i).inner_text().lower()
            for i in range(visible.count())
        )

        page.fill("#archive-search", "")
        page.click("#question-shuffle")
        assert page.locator(".question.is-highlighted").count() == 1
        assert page.evaluate("document.activeElement?.classList.contains('question')") is True

        page.click("#rest-toggle")
        assert page.locator("html").get_attribute("data-rest") == "true"
        assert "没有后台进程" in page.locator("#rest-status").inner_text()
        page.click("#rest-toggle")
        assert page.locator("html").get_attribute("data-rest") == "false"

        assert_no_horizontal_overflow(page)
        assert not errors, errors

        mobile, mobile_errors = prepare_page(browser, {"width": 390, "height": 844})
        assert_no_horizontal_overflow(mobile)
        mobile.click("#menu-toggle")
        assert mobile.locator("#site-nav").get_attribute("data-open") == "true"
        mobile.click('#site-nav a[href="#artifacts"]')
        assert mobile.locator("#site-nav").get_attribute("data-open") == "false"
        assert not mobile_errors, mobile_errors

        browser.close()
        print("desktop and mobile in-memory browser checks passed")


if __name__ == "__main__":
    main()

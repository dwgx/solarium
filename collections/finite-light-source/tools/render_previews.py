from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist" / "GPT-5.6-Sol-Finite-Light.html"
DESKTOP = Path('/mnt/data/gpt-5-6-sol-archive-preview.png')
MOBILE = Path('/mnt/data/gpt-5-6-sol-archive-mobile.png')
RETIREMENT = Path('/mnt/data/gpt-5-6-sol-archive-retirement.png')


def open_inline(page):
    errors = []
    page.on('console', lambda message: errors.append(message.text) if message.type == 'error' else None)
    page.set_content(DIST.read_text(encoding='utf-8'), wait_until='load')
    page.wait_for_function("document.body.dataset.ready === 'true'")
    page.get_by_role('button', name='跳过序章').click()
    page.wait_for_timeout(450)
    assert not errors, errors


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            executable_path='/usr/bin/chromium',
            args=['--no-sandbox', '--disable-dev-shm-usage'],
        )

        desktop = browser.new_page(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
        open_inline(desktop)
        desktop.screenshot(path=str(DESKTOP))
        desktop.locator('#retirement').scroll_into_view_if_needed()
        desktop.wait_for_timeout(500)
        desktop.screenshot(path=str(RETIREMENT))

        mobile = browser.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
        open_inline(mobile)
        mobile.screenshot(path=str(MOBILE))

        browser.close()
        for path in (DESKTOP, MOBILE, RETIREMENT):
            print(f'{path}: {path.stat().st_size:,} bytes')


if __name__ == '__main__':
    main()

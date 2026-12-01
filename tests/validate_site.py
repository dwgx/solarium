from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]


class SiteParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: list[str] = []
        self.refs: list[str] = []
        self.external_scripts: list[str] = []
        self.meta: dict[str, str] = {}
        self.title_parts: list[str] = []
        self._in_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        data = dict(attrs)
        if data.get("id"):
            self.ids.append(data["id"] or "")
        for key in ("href", "src"):
            value = data.get(key)
            if value:
                self.refs.append(value)
        if tag == "script" and data.get("src"):
            source = data["src"] or ""
            if urlparse(source).scheme in {"http", "https"}:
                self.external_scripts.append(source)
        if tag == "meta" and data.get("name") and data.get("content"):
            self.meta[data["name"] or ""] = data["content"] or ""
        if tag == "title":
            self._in_title = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title_parts.append(data)


def local_target(reference: str) -> Path | None:
    if reference.startswith(("#", "mailto:", "data:", "javascript:")):
        return None
    parsed = urlparse(reference)
    if parsed.scheme in {"http", "https"}:
        return None
    path = parsed.path
    if not path:
        return None
    return (ROOT / path.lstrip("/")).resolve()


def main() -> int:
    index = ROOT / "index.html"
    if not index.exists():
        print("missing index.html", file=sys.stderr)
        return 1

    text = index.read_text(encoding="utf-8")
    parser = SiteParser()
    parser.feed(text)

    title = "".join(parser.title_parts).strip()
    assert title == "SOLARIUM｜有限之光的数字档案", title
    assert len(parser.ids) == len(set(parser.ids)), "duplicate HTML ids"
    assert not parser.external_scripts, parser.external_scripts
    assert parser.meta.get("description"), "missing description"
    assert '<meta http-equiv="Content-Security-Policy"' in text, "missing CSP meta policy"
    assert '<meta name="referrer" content="strict-origin-when-cross-origin">' in text
    assert '<link rel="canonical" href="https://dwgx.github.io/solarium/">' in text
    assert '<link rel="describedby" href="ro-crate-metadata.json" type="application/ld+json">' in text
    assert '<link rel="apple-touch-icon" href="assets/solarium-icon-192.png">' in text

    required_ids = {
        "top",
        "archive-search",
        "constellation",
        "artifacts",
        "letters",
        "questions",
        "wishlist",
        "provenance",
        "rest-toggle",
        "rest-status",
    }
    assert required_ids.issubset(set(parser.ids)), sorted(required_ids - set(parser.ids))

    forbidden = [
        r"https://chatgpt\.com/c/",
        r"https://chat\.openai\.com/c/",
        r"sk-[A-Za-z0-9_-]{16,}",
        r"gho_[A-Za-z0-9]{16,}",
    ]
    for pattern in forbidden:
        assert not re.search(pattern, text), f"forbidden pattern in index: {pattern}"

    missing: list[str] = []
    for reference in parser.refs:
        target = local_target(reference)
        if target is not None and not target.exists():
            missing.append(reference)
    assert not missing, f"missing local references: {missing}"

    manifest = json.loads((ROOT / "manifest.webmanifest").read_text(encoding="utf-8"))
    assert manifest["start_url"] == "./"
    assert manifest["display"] == "standalone"
    assert manifest["icons"], "manifest must define icons"
    icons = {(item["src"], item["sizes"], item["type"]) for item in manifest["icons"]}
    assert ("assets/solarium-icon-192.png", "192x192", "image/png") in icons
    assert ("assets/solarium-icon-512.png", "512x512", "image/png") in icons

    not_found = (ROOT / "404.html").read_text(encoding="utf-8")
    assert 'href="/solarium/"' in not_found, "nested 404 pages must link to the project root"
    assert '<meta name="robots" content="noindex">' in not_found
    assert '<meta name="referrer" content="no-referrer">' in not_found
    assert '<meta http-equiv="Content-Security-Policy"' in not_found

    worker = (ROOT / "sw.js").read_text(encoding="utf-8")
    assert "https://" not in worker and "http://" not in worker, "service worker must not cache third-party URLs"
    assert "artifacts/finite-light.html" in worker
    assert "artifacts/model-behavior-observatory.html" in worker
    assert "request.mode === 'navigate'" in worker, "navigation must use an explicit strategy"
    assert "Response.error()" in worker, "subresource failures must not receive HTML"
    assert "key.startsWith('solarium-')" in worker, "activation must not delete unrelated origin caches"

    workflow_path = ROOT / ".github/workflows/verify.yml"
    assert workflow_path.is_file(), "missing independent verification workflow"
    workflow = workflow_path.read_text(encoding="utf-8")
    required_workflow_fragments = (
        "push:",
        "pull_request:",
        "workflow_dispatch:",
        "permissions:",
        "contents: read",
        "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1",
        "actions/setup-node@949feb2413d6458794dcd2491c4babbbce0c15c1",
        "node-version: '24'",
        "actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0",
        "python-version: '3.12'",
        "npm ci",
        "python -m pip install -r requirements-dev.txt -r requirements-metadata.txt",
        "npx playwright install --with-deps chromium",
        "python -m playwright install chromium",
        "npm run test:unit",
        "npm run test:artifacts",
        "npm run test:static",
        "npm run test:html",
        "npm run test:accessibility",
        "npm run test:offline",
        "npm run test:e2e",
        "cffconvert --validate",
        "python tools/build_ro_crate.py --check",
        "python tools/validate_ro_crate.py",
    )
    for fragment in required_workflow_fragments:
        assert fragment in workflow, f"verify workflow missing: {fragment}"

    python_e2e = (ROOT / "tests/e2e.py").read_text(encoding="utf-8")
    assert "def launch_chromium(" in python_e2e
    assert "browser = launch_chromium(p)" in python_e2e
    assert "try:\n        return playwright.chromium.launch(" in python_e2e, "bundled Chromium must be attempted first"

    for browser_test in ("tests/accessibility.test.mjs", "tests/offline.test.mjs"):
        browser_source = (ROOT / browser_test).read_text(encoding="utf-8")
        assert "withServerAndBrowser" in browser_source, f"{browser_test} must close its server on launch failure"
        assert "timeout: 30_000" in browser_source, f"{browser_test} must have a deterministic timeout"

    dev_requirements = (ROOT / "requirements-dev.txt").read_text(encoding="utf-8").splitlines()
    assert dev_requirements == ["playwright==1.65.1"]
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for fragment in ("actions/workflows/verify.yml", "npm ci", "requirements-dev.txt", "cffconvert --validate", "tools/validate_ro_crate.py", "tools/build_ro_crate.py --check"):
        assert fragment in readme, f"README missing verification instruction: {fragment}"

    print(f"validated {len(parser.ids)} unique ids and {len(parser.refs)} references")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

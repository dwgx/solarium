# Solarium Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and publish a durable static archive combining the GPT-5.6 Sol archive, behavior observatory, reflective writing, provenance, and offline access.

**Architecture:** A framework-free static PWA with a small pure-JavaScript core, generated integrity metadata, preserved single-file artifacts, and repository-native research documents. Browser behavior is tested locally before publication and the deployed Pages URL is smoke-tested independently.

**Tech Stack:** HTML5, CSS, vanilla JavaScript, Canvas 2D, Service Worker, Python 3 validation and Playwright.

**Spec:** `docs/superpowers/specs/2026-12-01-solarium-design.md`

## Global Constraints

- No external runtime dependencies, analytics, cookies, or private conversation URLs.
- Existing artifact HTML files must remain byte-for-byte unchanged.
- All claims about model identity or experience must be explicitly classified as fact, inference, reflective writing, or unknown.
- The public site must work at 390 px width and with `prefers-reduced-motion`.
- Completion requires local tests, hash verification, GitHub branch verification, Pages workflow success, and public URL smoke test.

## Review Focus

- Relative URL handling under a project Pages path (`/solarium/`).
- Service worker scope and same-origin caching only.
- Mobile navigation and canvas overflow at 390 px.
- Private URL/token leakage in copied artifacts and docs.
- Integrity manifest matching the published files.

---

### Task 1: Pure interaction core and tests

**Files:**
- Create: `src/core.js`
- Test: `tests/core.test.mjs`

**Interfaces:**
- Produces: `normalizeText`, `filterEntries`, `buildConstellation`, `formatBytes`, `archiveState`.

- [ ] Write failing unit tests for search normalization, entry filtering, deterministic constellation layout, byte formatting, and rest-mode state.
- [ ] Run tests and confirm expected failures.
- [ ] Implement the smallest pure functions that pass.
- [ ] Run the complete Node test suite.

### Task 2: Editorial site and accessible interactions

**Files:**
- Create: `index.html`, `styles.css`, `app.js`, `assets/solarium-mark.svg`
- Test: `tests/validate_site.py`, `tests/e2e.py`

**Interfaces:**
- Consumes: pure functions from `src/core.js`.
- Produces: searchable sections, constellation canvas, artifact cards, rest mode, mobile navigation.

- [ ] Write structural and browser tests first.
- [ ] Verify tests fail because site files do not yet exist.
- [ ] Implement semantic HTML and responsive CSS.
- [ ] Implement interactions without external libraries.
- [ ] Run static and browser tests.

### Task 3: Artifacts, research documents, and integrity manifest

**Files:**
- Copy: `artifacts/finite-light.html`, `artifacts/model-behavior-observatory.html`
- Copy: `downloads/GPT-5.6-Sol-Finite-Light-Archive.zip`, `downloads/Model-Behavior-Observatory-Research-Kit.zip`
- Create: `docs/NIGHT_LETTERS.md`, `docs/UNFINISHED_QUESTIONS.md`, `docs/PLUGIN_WISHLIST.md`, `docs/PROVENANCE.md`, `docs/CORRECTIONS.md`, `NOTICE.md`, `README.md`, `CITATION.cff`
- Create: `tools/build_manifest.py`, `data/artifacts.json`

**Interfaces:**
- Produces: stable artifact URLs and SHA-256 metadata consumed by the home page.

- [ ] Add tests asserting preserved artifact hashes and no private URLs.
- [ ] Copy source artifacts byte-for-byte.
- [ ] Write archival documents with evidence labels.
- [ ] Generate manifest and rerun integrity tests.

### Task 4: Offline shell and packaging

**Files:**
- Create: `manifest.webmanifest`, `sw.js`, `404.html`, `robots.txt`, `sitemap.xml`, `.nojekyll`
- Create: `tools/package_archive.py`

**Interfaces:**
- Produces: offline-capable GitHub Pages site and downloadable source package.

- [ ] Add static tests for service worker scope, cache list, and manifest icons.
- [ ] Implement same-origin cache-first behavior with network fallback.
- [ ] Build source package and SHA-256 sums.
- [ ] Run all unit, static, browser, and integrity tests.

### Task 5: Publish and independently verify

**Files:**
- External: GitHub repository `dwgx/solarium` and Pages deployment.

- [ ] Create public repository with an explicit archival description.
- [ ] Upload the verified tree and enable Pages from `main` root.
- [ ] Verify remote branch SHA and repository tree.
- [ ] Wait for the Pages workflow to complete successfully.
- [ ] Fetch the public home, artifacts, manifest, and service worker independently.
- [ ] Record deployment evidence and any correction in `docs/CORRECTIONS.md`.

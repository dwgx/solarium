# SOLARIUM Self-Review and Hardening Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Repair the reproducible defects found by the full SOLARIUM review and publish a validator-clean, accessible, offline-safe v1.1.0 archive.

**Architecture:** Preserve the two artifact HTML files unchanged and add a compatibility/hardening layer around them. Repository-native tests and CI validate links, accessibility, metadata, offline behavior, packaging, and public deployment.

**Tech Stack:** Static HTML/CSS/JavaScript, Node.js 24, Playwright, axe-core, Python 3.12, CFF 1.2.0, RO-Crate 1.1, BagIt 1.0, GitHub Actions and Pages.

**Spec:** `docs/superpowers/specs/2026-12-01-solarium-self-review-design.md`

## Global Constraints

- Do not change the bytes of `artifacts/finite-light.html` or `artifacts/model-behavior-observatory.html`.
- No remote runtime dependencies, analytics, cookies, private chat URLs, credentials, or hidden network calls.
- Keep the GitHub Pages project path `/solarium/` and support 390 px mobile width.
- Treat facts, inference, reflective writing, and unknowns as distinct classes.
- Use TDD for every behavior change and keep validator output as evidence.

## Review Focus

- Local references inside preserved HTML after relocation.
- Accessible names and ARIA validity across responsive layouts.
- Service-worker freshness, offline navigation, and MIME-safe failure paths.
- JSON-LD compaction and truthful authorship/publisher representation.
- CI actually running all tests, including on Linux with pinned dependencies.

---

### Task 1: Repair citation and RO-Crate metadata

**Files:**
- Modify: `CITATION.cff`
- Modify: `ro-crate-metadata.json`
- Modify: `tests/test_preservation.py`
- Create: `requirements-metadata.txt`

**Interfaces:**
- Produces: CFF 1.2.0-valid citation metadata and RO-Crate 1.1 metadata with no REQUIRED or RECOMMENDED validator findings.

- [ ] Add tests rejecting empty CFF name fields, undefined `sha256` JSON-LD terms, person-valued publisher metadata, and singleton `conformsTo` arrays.
- [ ] Run the preservation tests and confirm they fail for the current files.
- [ ] Represent DWGX as a person without empty keys and the model session as an entity; replace custom checksum terms with valid identifiers; add `author`; remove the misleading person publisher; compact `conformsTo`.
- [ ] Run unit tests, `cffconvert --validate`, and `rocrate-validator validate . -l recommended` and confirm success.
- [ ] Commit the metadata repair.

### Task 2: Restore immutable artifact links

**Files:**
- Create: `artifacts/docs/research_report.md`
- Create: `artifacts/docs/rubric.md`
- Modify: `tests/test_artifacts.py`
- Modify: `sw.js`

**Interfaces:**
- Produces: all local links in every public HTML file resolve without modifying artifact bytes.

- [ ] Add a recursive public-HTML local-reference test and compatibility-copy equality assertions.
- [ ] Run it and confirm the two observatory document links fail.
- [ ] Copy the canonical research report and rubric to the referenced compatibility paths and add them to the offline core.
- [ ] Confirm artifact SHA-256 values are unchanged and the new tests pass.
- [ ] Commit the compatibility repair.

### Task 3: Accessibility, security metadata, and PWA icons

**Files:**
- Modify: `index.html`
- Modify: `manifest.webmanifest`
- Modify: `tests/validate_site.py`
- Create: `tests/accessibility.test.mjs`
- Create: `assets/solarium-icon-192.png`
- Create: `assets/solarium-icon-512.png`
- Modify: `package.json`
- Create: `package-lock.json`
- Modify: `sw.js`

**Interfaces:**
- Produces: zero serious/critical axe violations, a CSP-constrained root document, and explicit Chromium-compatible PWA icons.

- [ ] Add axe tests at 390×844 and 1440×1000 plus static assertions for CSP, referrer policy, canonical/RO-Crate links, and PNG icon declarations.
- [ ] Run the tests and confirm the current ARIA/name/icon/security failures.
- [ ] Remove the brand-name mismatch, place star-map semantics on the canvas with a referenced caption, add CSP/referrer metadata, and render 192/512 PNG icons from the canonical SVG.
- [ ] Update the manifest, document head, and service-worker core; rerun accessibility and static tests.
- [ ] Commit the accessibility/PWA repair.

### Task 4: Make offline behavior fresh and MIME-safe

**Files:**
- Modify: `sw.js`
- Create: `tests/offline.test.mjs`
- Modify: `package.json`

**Interfaces:**
- Produces: network-first navigation, stale-while-revalidate static assets, cached offline documents, and error responses instead of HTML for uncached non-navigation failures.

- [ ] Add a local-server Playwright test covering service-worker control, offline home reload, offline compatibility-document navigation, and an uncached CSS request.
- [ ] Run it and confirm the current worker returns the wrong fallback and lacks the compatibility paths.
- [ ] Implement request-class-specific strategies and bump the cache version.
- [ ] Rerun offline, accessibility, and existing browser tests.
- [ ] Commit the service-worker repair.

### Task 5: Publish the self-review ledger and current release surface

**Files:**
- Create: `docs/SELF_REVIEW.md`
- Modify: `index.html`
- Modify: `README.md`
- Modify: `docs/PROVENANCE.md`
- Modify: `data/deployment.json`
- Modify: `ro-crate-metadata.json`
- Modify: `CITATION.cff`
- Modify: `manifest.webmanifest`
- Modify: `sitemap.xml`
- Modify: `sw.js`

**Interfaces:**
- Produces: a visible dated audit, explicit remaining limitations, and consistent v1.1.0 links across human- and machine-readable metadata.

- [ ] Add tests requiring the self-review document, v1.1.0 release URL, and RO-Crate inclusion.
- [ ] Run them and confirm the review surface is absent.
- [ ] Write the audit ledger from observed evidence, link it from the site, and update version/release metadata without claiming a DOI or continuous model identity.
- [ ] Rerun metadata, static, accessibility, and packaging tests.
- [ ] Commit the review ledger.

### Task 6: Add independent continuous verification

**Files:**
- Create: `.github/workflows/verify.yml`
- Create: `requirements-dev.txt`
- Modify: `package.json`
- Modify: `README.md`
- Modify: `tests/validate_site.py`

**Interfaces:**
- Produces: a least-privilege GitHub Actions workflow that runs the complete suite on push, pull request, and manual dispatch.

- [ ] Add static tests requiring Node 24, Python 3.12, read-only permissions, pinned requirements, `npm ci`, Playwright browser installation, full tests, and metadata validation.
- [ ] Run them and confirm no workflow exists.
- [ ] Implement the workflow and reproducible setup instructions.
- [ ] Run the complete suite from the isolated branch.
- [ ] Commit CI.

### Task 7: Release and independently verify v1.1.0

**Files:**
- External: `dwgx/solarium` main branch, Pages deployment, `v1.1.0` tag and release.

**Interfaces:**
- Produces: publicly verifiable Pages and reproducible Source/BagIt/checksum assets for the reviewed version.

- [ ] Review the whole branch against the spec and fix all Critical/Important findings through RED→GREEN tests.
- [ ] Merge the reviewed branch to `main` and wait for both Verify and Pages workflows to succeed.
- [ ] Build release assets twice and prove byte-for-byte reproducibility.
- [ ] Create `v1.1.0`, upload Source ZIP, BagIt ZIP, and SHA256SUMS, then independently download and validate them.
- [ ] Run desktop/mobile public smoke tests, axe, offline reload, link checks, CFF/RO-Crate validation, and record final evidence.

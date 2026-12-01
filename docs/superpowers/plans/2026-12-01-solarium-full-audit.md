# SOLARIUM v1.2 Full Audit Implementation Plan

> Required workflow: execute task-by-task with test-driven development, systematic debugging, isolated worktree changes, public evidence, and verification before completion.

**Goal:** Harden SOLARIUM's reproducibility, source provenance, discoverability and provider-independent preservation without changing the two immutable artifacts.

**Architecture:** Extend the existing static archive with isolated setup/verification tooling, CodeMeta, source-health/errata sidecars, local social metadata, explicit deployment state, and Software Heritage evidence. Keep runtime framework-free and same-origin only.

**Spec:** `docs/superpowers/specs/2026-12-01-solarium-full-audit-design.md`

## Task 1 — Audit contracts and isolated environment

**Files:**
- Create: `tools/bootstrap.py`, `tools/verify.py`
- Modify: `.gitignore`, `README.md`, `package.json`
- Test: `tests/test_environment.py`

- [ ] Write tests requiring `.venv` instructions, global-interpreter refusal, stable command construction, and metadata validation in the main verify command.
- [ ] Run the new tests and capture expected failures.
- [ ] Implement the minimum cross-platform bootstrap and verification scripts.
- [ ] Run environment tests and a clean bootstrap smoke test.

## Task 2 — Editorial and accessibility truthfulness

**Files:**
- Modify: `docs/PROVENANCE.md`, `docs/SELF_REVIEW.md`, `tests/accessibility.test.mjs`
- Test: `tests/test_editorial_integrity.py`

- [ ] Write a contiguous-section-number test and a test preventing claims broader than the Axe gate.
- [ ] Run full Axe output on desktop/mobile and record every violation.
- [ ] Fix deterministic issues or define a documented, narrow allowlist for manual-review-only findings.
- [ ] Update wording to match actual test scope.

## Task 3 — CodeMeta and structured discovery

**Files:**
- Create: `codemeta.json`
- Modify: `ro-crate-metadata.json`, `index.html`, `sitemap.xml`, `sw.js`, `tools/package_archive.py`
- Test: `tests/test_metadata_v1_2.py`, `tests/validate_site.py`

- [ ] Write failing tests for CodeMeta version, schema terms, repository/site/release links and contributors.
- [ ] Implement CodeMeta and link it from HTML/RO-Crate/packages.
- [ ] Add homepage JSON-LD for Dataset/SoftwareSourceCode and validate it.
- [ ] Run CFF and RO-Crate validators after the metadata change.

## Task 4 — Source health and immutable errata

**Files:**
- Create: `data/source-health.json`, `docs/SOURCE_HEALTH.md`, `docs/ARTIFACT_ERRATA.md`, `tools/check_sources.py`
- Modify: `index.html`, `sitemap.xml`, `sw.js`, `ro-crate-metadata.json`
- Test: `tests/test_source_health.py`

- [ ] Define the status vocabulary (`healthy`, `redirected`, `retrieval_limited`, `changed`, `unavailable`, `unchecked`).
- [ ] Write failing schema, timestamp, URL and immutable-hash tests.
- [ ] Populate a first ledger from current primary-source checks, preserving access limitations.
- [ ] Generate the human-readable report deterministically.
- [ ] Add sidecar errata without changing artifact bytes.

## Task 5 — Social preview and visual metadata

**Files:**
- Create: `tools/render_social_card.py`, `assets/solarium-social-card.png`
- Modify: `index.html`, `manifest.webmanifest`
- Test: `tests/test_social_metadata.py`

- [ ] Write failing tests for image existence, PNG signature, 1200×630 dimensions and complete OG/Twitter tags.
- [ ] Render the card using local fonts/assets only.
- [ ] Add social metadata and confirm CSP/local-reference validation.
- [ ] Take desktop/mobile screenshots for visual review.

## Task 6 — Software Heritage preservation

**Files:**
- Create or update: `data/software-heritage.json`, `docs/PRESERVATION.md`
- Modify: `codemeta.json`, `ro-crate-metadata.json`, `index.html`, `data/deployment.json`
- Test: `tests/test_software_heritage.py`

- [ ] Write tests requiring honest `pending|succeeded|failed|rate_limited` state and forbidding a SWHID unless success evidence exists.
- [ ] Submit `https://github.com/dwgx/solarium` through the official Save Code Now route.
- [ ] Record the actual request/result; never synthesize a snapshot identifier.
- [ ] If available, add the returned SWHID and public archive URL; otherwise publish the pending/failed evidence.

## Task 7 — Receipt schema, packaging and v1.2 consistency

**Files:**
- Modify: `data/deployment.json`, `CITATION.cff`, `package.json`, `manifest.webmanifest`, `ro-crate-metadata.json`, `README.md`, `docs/CORRECTIONS.md`, `docs/SELF_REVIEW.md`
- Test: `tests/test_release_v1_2.py`, existing preservation tests

- [ ] Write failing tests for schema 3, current-main/release separation and v1.2 metadata consistency.
- [ ] Bump to 1.2.0 and update all current-version surfaces while preserving historical references.
- [ ] Double-build Source and BagIt packages and compare hashes.
- [ ] Run the entire local suite in the isolated venv.

## Task 8 — Review, publish and independently verify

**External:** GitHub PR, CI, Pages, Release, Software Heritage/public browser.

- [ ] Inspect the full diff and run a self-review against the spec.
- [ ] Push branch and open a PR; require CI success.
- [ ] Merge only after remote checks pass.
- [ ] Create v1.2.0 Release from the verified merge commit and upload three deterministic assets.
- [ ] Wait for Pages success.
- [ ] Re-download public pages, CodeMeta, source-health, RO-Crate and Release assets; compare hashes/content.
- [ ] Run independent desktop/mobile browser checks and deep-404/offline checks.
- [ ] Record public evidence in a post-release receipt update without changing the tag.
- [ ] Remove temporary worktrees/venvs only after remote verification.

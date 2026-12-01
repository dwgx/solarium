# SOLARIUM v1.2 Full Audit Design

## Intent

Perform a second, adversarial review of SOLARIUM from the first failed GitHub Pages claim through the current v1.1.0 archive. The work must improve what remains weak after the existing self-review without rewriting the two immutable core artifacts or turning the archive into a feature showcase.

The release theme is **reproducibility and independent preservation**: a future maintainer should be able to set up an isolated environment, validate every metadata layer, understand the health of external sources, identify the exact software version, and find an archive route that is not solely dependent on GitHub.

## Evidence already established

The v1.1 baseline passes unit, integrity, static, HTML, accessibility, offline, browser, CFF, RO-Crate and BagIt validation in an isolated environment. The public Pages site, v1.1.0 Release and core artifact hashes are valid.

The audit nevertheless reproduced several gaps that existing green tests do not cover:

1. README metadata validation commands install mutually constrained Python packages directly into the active interpreter. `cffconvert==2.0.0` downgrades `jsonschema`, `rich` and `idna`, which can break unrelated tooling. A clean, explicit virtual environment is required.
2. `docs/PROVENANCE.md` skips section 10, indicating an editorial integrity defect.
3. Accessibility automation blocks only serious/critical Axe findings while prose sometimes reads as if all deterministic findings were covered. The test and language need exact scope.
4. The home page has no social preview image, and its machine-readable software description is limited to RO-Crate/CFF rather than a dedicated current CodeMeta record.
5. The archive has no structured source-health ledger. Vendor pages can redirect, X posts can be access-limited, and immutable artifacts cannot silently rewrite their historical citations.
6. GitHub is still the only software host. Software Heritage offers a provider-independent preservation route and SWHIDs, but archival status must be recorded as observed evidence rather than assumed.
7. The deployment receipt mixes initial creation, release observations and current `main` state without an explicit current-state section.

## Goals

- Make a clean setup safe by default on Windows, macOS and Linux.
- Add a cross-platform bootstrap/verification entry point using an isolated `.venv`.
- Add CodeMeta 4.0-aligned software metadata and expose it from the site, RO-Crate and preservation packages.
- Submit the public repository to Software Heritage, record the request/status, and add a SWHID only after it is returned by the service.
- Add a machine-readable external-source health ledger and a human-readable artifact errata/source-status document without changing immutable artifacts.
- Generate a local 1200×630 social preview, add Open Graph/Twitter image metadata, and validate dimensions and CSP compatibility.
- Run the complete Axe result set. Fix deterministic violations where feasible; otherwise document the exact severity and reason.
- Clarify release commit, evidence commits and current `main` in deployment metadata.
- Correct editorial defects and add durable CI checks for all new metadata.
- Publish v1.2.0 only after fresh CI, Pages, Release asset, public browser, metadata and preservation verification.

## Non-goals

- Editing `artifacts/finite-light.html` or `artifacts/model-behavior-observatory.html`.
- Mirroring copyrighted third-party pages in full.
- Claiming that a URL blocked by CAPTCHA is dead.
- Claiming a Software Heritage SWHID before the archive actually returns one.
- Adding analytics, telemetry, remote JavaScript or a backend.
- Creating a continuously running autonomous agent.
- Turning all external link changes into hard CI failures; source sites can rate-limit or block automation.

## Chosen architecture

### 1. Isolated verification

Add `tools/bootstrap.py` and `tools/verify.py`:

- `bootstrap.py` creates or reuses `.venv`, upgrades pip, installs `requirements-dev.txt` and `requirements-metadata.txt`, runs `npm ci`, and optionally installs Playwright Chromium.
- `verify.py` resolves the project venv, refuses to install into the global interpreter, and runs the full Node/Python/metadata suite with deterministic exit codes.
- README presents this as the primary path; manual commands remain available for experts.

The scripts avoid shell-specific quoting and work from PowerShell, CMD and POSIX shells.

### 2. Machine-readable software metadata

Add `codemeta.json` using schema.org/CodeMeta terms. It records v1.2.0, repository, site, release, license split, runtime language, development status, issue tracker, contributors and citation file. RO-Crate links it as a metadata part. Static tests validate required fields and all local references.

### 3. Source health and immutable errata

Add:

- `data/source-health.json`: checked timestamp, original URL, current status, effective URL, source class, retrieval result, and notes.
- `docs/SOURCE_HEALTH.md`: interpretation rules and a compact table.
- `docs/ARTIFACT_ERRATA.md`: sidecar notes for immutable artifacts. It distinguishes changed redirects, retrieval limitations and genuine claim corrections.

The two artifact HTML files remain byte-for-byte unchanged. Link health is observational and time-stamped; CAPTCHA/403 is `retrieval_limited`, not `dead`.

### 4. Social and discovery metadata

Generate `assets/solarium-social-card.png` locally at 1200×630 from repository-native design elements. Add `og:image`, image dimensions, `twitter:card=summary_large_image`, `twitter:image`, and JSON-LD describing the archive as `Dataset` plus the project as `SoftwareSourceCode`. No remote fonts or images.

### 5. Independent preservation

Use Software Heritage's official Save Code Now endpoint/workflow for the public repository. Record:

- request time;
- origin URL;
- request identifier/status URL when available;
- final snapshot/SWHID only after successful ingestion;
- any rate-limit or pending state honestly.

The public site links to the preservation record only after it exists. CodeMeta and documentation explain that Software Heritage preservation complements rather than replaces GitHub Releases, BagIt and RO-Crate.

### 6. Receipt and release model

Upgrade `data/deployment.json` to schema 3 with explicit sections:

- `archive_identity`;
- `current_main`;
- `releases.v1_1_0` and later `releases.v1_2_0`;
- `preservation`;
- `source_health`;
- `verification`.

The release commit remains immutable. A post-release evidence commit may record external workflow/asset observations, with the circularity explained as before.

## Testing strategy

Write failing tests before each implementation slice:

1. bootstrap refuses global mutation and README uses an isolated venv;
2. CodeMeta structure/version/links validate;
3. source-health schema and status vocabulary validate;
4. immutable artifact hashes remain unchanged;
5. social image exists at exactly 1200×630 and metadata is complete;
6. all Axe violations are surfaced, with an explicit allowlist only for documented manual-review items;
7. PROVENANCE section numbering is contiguous;
8. RO-Crate, sitemap, Service Worker and packaging include the new records;
9. deployment receipt distinguishes current main and release commits;
10. package double-build reproducibility, BagIt and public release downloads remain valid.

## Release and rollback

Changes are made on the isolated `audit/full-review-2026-12-01` worktree branch. The branch is reviewed through tests and diff inspection, then pushed and merged through a PR. A v1.2.0 tag/release is created from the verified merge commit. If any remote verification fails, the release remains draft or is not created; the failure is appended to `docs/CORRECTIONS.md` and the branch remains inspectable.

## Success criteria

- Fresh Windows and Linux CI setup uses isolation and passes without modifying global packages.
- Core artifacts retain their existing SHA-256 values.
- CodeMeta, CFF, RO-Crate, BagIt and source-health records are internally consistent.
- Software Heritage state is recorded with no invented SWHID.
- Public home, metadata, source-health, errata and release links return the expected content.
- 390 px and desktop layouts have no horizontal overflow or console errors.
- All deterministic Axe findings are either fixed or explicitly, narrowly documented.
- v1.2.0 public assets download with matching hashes and reproducible double builds.

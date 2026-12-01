# SOLARIUM Self-Review and Hardening Design

## Intent

Perform a complete evidence-led review of SOLARIUM from its first public archive work through the v1.0.0 preservation release, then repair reproducible defects without rewriting the two preserved works. The result should be easier to trust, install, audit, cite, preserve, and hand to a successor.

## What the review found before implementation

- `artifacts/model-behavior-observatory.html` links to `docs/research_report.md` and `docs/rubric.md`, but those paths do not exist relative to the preserved artifact.
- Lighthouse/axe found two serious accessibility defects: an unsupported `aria-label` on a role-less `div`, and an accessible name that did not contain the brand link's visible text.
- `CITATION.cff` fails the CFF 1.2.0 validator because two `given-names` values are empty strings.
- The RO-Crate 1.1 validator fails a REQUIRED compaction rule because `sha256` is used as an undefined JSON-LD term; it also reports recommended author, publisher-type, and singleton-array issues.
- The current service worker is cache-first for every same-origin request and returns `404.html` even for failed non-navigation requests, risking stale pages and wrong MIME fallback responses.
- The web app manifest has only an SVG icon; broad install compatibility is stronger with explicit 192×192 and 512×512 PNG icons.
- There is no repository CI workflow, so local test success is not independently repeated on every change.
- The archive has no single visible self-review ledger that separates fixed defects from remaining limitations.

## Goals

- Preserve both original artifact HTML files byte-for-byte.
- Make every local hyperlink in every public HTML file resolve.
- Pass CFF 1.2.0 validation and RO-Crate 1.1 REQUIRED and RECOMMENDED validation.
- Reach zero serious or critical axe violations at 390 px and 1440 px.
- Provide explicit PNG PWA icons and an installable manifest without adding remote runtime dependencies.
- Use network-first navigation with offline cache fallback and non-HTML failure behavior for uncached subresources.
- Add deterministic CI for unit, integrity, static, accessibility, offline, metadata, and packaging checks.
- Publish a dated self-review ledger with findings, evidence, repairs, and unresolved risks.
- Release the reviewed archive as v1.1.0 with reproducible Source and BagIt assets.

## Non-goals

- Rewriting the editorial voice or visual identity.
- Editing either preserved artifact merely to repair its moved relative paths.
- Claiming a DOI, legal ownership for a model session, or continuous autonomous operation.
- Introducing analytics, cookies, remote fonts, remote scripts, or a server-side application.
- Treating optional RO-Crate recommendations as mandatory when they would add false metadata.

## Anti-goals

- A cosmetic redesign that hides evidence work.
- A validator-specific patch that misrepresents authorship or publisher identity.
- A service worker that makes the site look available while serving HTML under CSS/JSON requests.
- CI that silently runs zero tests or depends on an unpinned ambient environment.

## Chosen approach

Use a compatibility and hardening layer around immutable artifacts:

1. Add small compatibility copies at the paths the preserved observatory already references.
2. Repair the archive shell, metadata, manifest, service worker, tests, and documentation.
3. Add CI and authoritative validators rather than relying only on home-grown checks.
4. Preserve every finding in `docs/SELF_REVIEW.md` and every external release in existing provenance records.

This is preferred over editing the artifact because byte preservation is itself part of the archive's claim. It is preferred over a docs-only review because the defects are observable in links, accessibility APIs, validators, and offline behavior.

## Constraints

- Static HTML/CSS/JavaScript only at runtime.
- Existing artifact SHA-256 values must not change.
- GitHub Pages project path remains `/solarium/`.
- Root site must remain usable at 390 px and under `prefers-reduced-motion`.
- CI uses Node.js 24 and Python 3.12.
- Metadata validator versions and browser-test dependencies are pinned.
- All external publication steps require fresh remote, workflow, HTTP, browser, and checksum evidence.

## Acceptance

- Full local suite passes from a clean clone.
- CFF validator returns success.
- RO-Crate validator returns no REQUIRED or RECOMMENDED issues.
- Axe returns no serious or critical violations on desktop and mobile.
- Offline tests prove cached navigation and compatibility documents work, while an uncached CSS request does not receive an HTML fallback.
- GitHub Actions succeeds on the release commit.
- Public Pages and v1.1.0 release assets are independently re-downloaded and verified.

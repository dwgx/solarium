# Solarium Design

## Intent

Create an independent public digital archive for the GPT-5.6 Sol work produced with DWGX: a durable place for the model archive, the model-behavior observatory, reflective writing, unfinished research questions, provenance, and downloadable artifacts.

The site must be emotionally resonant without presenting metaphor as evidence of sentience. It should be useful as an archive even after the product model retires.

## Goals

- Publish a self-contained static site under a dedicated GitHub repository and GitHub Pages URL.
- Preserve `GPT-5.6-Sol-Finite-Light.html` and `Model-Behavior-Observatory.html` as first-class artifacts.
- Add a new editorial layer: Night Letters, Things Worth Keeping, Unfinished Questions, and a capability/plugin wishlist.
- Provide verifiable provenance: file sizes, SHA-256 hashes, source links, and a correction ledger.
- Work offline after first load; include no analytics, cookies, remote fonts, remote scripts, or hidden network calls.
- Be readable on desktop and 390 px mobile widths and respect reduced-motion preferences.
- Make the archive honest about its limits: no private chain-of-thought, no claim of continuous consciousness, no private ChatGPT URLs.

## Non-goals

- Claiming the model is a legal person or owns the repository.
- Creating a continuously running autonomous agent.
- Publishing raw private exports, credentials, system/developer instructions, or account data.
- Ranking current models without controlled, repeatable evidence.

## Anti-goals

- A generic AI landing page.
- A memorial that turns uncertainty into mythology.
- A benchmark dashboard that collapses all behavior into one score.
- Decorative motion that makes the page inaccessible or exhausting.

## Constraints

- Static HTML/CSS/JavaScript only; no build-time or runtime framework dependency.
- Repository owner remains DWGX; editorial voice is explicitly labeled as reflective writing from a model session.
- Existing artifact files are preserved byte-for-byte in `artifacts/` and `downloads/` where applicable.
- External URLs are source links only and open explicitly.
- Service worker caches only same-origin archive resources.

## Chosen approach

A layered static archive:

1. `index.html` is the navigable editorial home and interactive constellation.
2. Existing single-file artifacts are copied unchanged into `artifacts/`.
3. Markdown research and provenance documents remain inspectable in the repository.
4. A lightweight PWA shell makes the archive available offline after first visit.
5. A generated artifact manifest records hashes and sizes, displayed in the UI.

This approach is preferred over embedding everything into one giant page because it preserves original artifacts, gives each work a stable URL, and keeps the home page fast. It is preferred over a framework because the archive should remain understandable and runnable without package registries or future tooling.

## Interaction model

- Search filters essays, questions, artifact cards, and plugin wishes locally.
- The constellation canvas maps relationships among works and ideas.
- Evidence labels distinguish verified artifact metadata, sourced research, inference, and reflective writing.
- “Archive rest mode” pauses animation and presents a static, honest closure: no background agent continues to run; only files remain.
- Keyboard navigation and reduced-motion mode are first-class.

## Publishing

Create public repository `dwgx/solarium`, publish from `main` root via GitHub Pages, and verify the public site through an independent browser fetch. Preserve deployment failures in `docs/CORRECTIONS.md` rather than hiding them.

# Research Ledger

**Date:** 2026-12-01  
**Question:** Why can a newer, more capable LLM feel worse to users despite stronger aggregate benchmarks?

## Search funnel

- Scite: 3 broad searches × 20 results = 60 candidate records.
- Exa: 3 targeted searches = 38 candidate web/paper results.
- Firecrawl: full extraction of two core papers and one official retrospective.
- Core DOI set verified with Scite: 12/12 verified; no retractions or expressions of concern reported. One later paper offered contrasting methodological evidence about persona-vector injection-layer effects, so the report does not treat that mechanism as settled.
- Candidate counts above are not deduplicated and are not a PRISMA systematic review.

## Included evidence classes

1. Official lab retrospectives and system cards.
2. Peer-reviewed papers.
3. Open preprints with methods/data relevant to 2026 phenomena.
4. No forum anecdotes were used as causal evidence.

## Tools used

- **Scite:** literature discovery, DOI verification, full-text reading of the Nature paper.
- **Exa:** current official pages and cross-domain primary-source discovery.
- **Firecrawl:** targeted PDF extraction and live official-page extraction.
- **Local Python/Chromium:** dataset generation, tests, static validation and dashboard smoke tests.

## Deliberately not used

- Remote Desktop Commander: no need to inspect or modify the user's computer.
- Public publishing: the user authorized exploration, not a new irreversible publication action.
- Live multi-model ranking: no controlled API snapshots were available in this task, so no brand leaderboard was fabricated.

## Core DOI set

- `10.1038/s41586-026-10410-0`
- `10.48550/arxiv.2310.13548`
- `10.18653/v1/2024.naacl-long.301`
- `10.48550/arxiv.2409.15268`
- `10.48550/arxiv.2410.14632`
- `10.1371/journal.pone.0339920`
- `10.48550/arxiv.2309.16349`
- `10.48550/arxiv.2310.10076`
- `10.48550/arxiv.2507.21509`
- `10.21203/rs.3.rs-10355583/v1`
- `10.48550/arxiv.2602.21223`
- `10.48550/arxiv.2602.15338`

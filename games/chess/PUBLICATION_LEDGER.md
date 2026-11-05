# Chess Codex — publication and evidence ledger

Created 2026-11-05. Truthfulness rule: only committed content and observed CI evidence count as completed.

| Deliverable | Planned | Verified | Current state |
|---|---:|---:|---|
| Series catalogue and editorial contract | 1 | 1 (documented) | Source-ready |
| Volume I explanatory text | 1 | Not independently copy-edited | Draft source |
| Volume I exercise books | 10 × 1,000 | 0 at baseline | Build pipeline supplied; output requires execution and QA |
| Volume I answer books and print cards | 10 + 10 | 0 at baseline | Generation code supplied; proofing pending |
| Volumes II–VI | 5 volumes | 0 completed books | Scaffolded with research standards |
| Engine-reviewed positions | 10,000 target | 0 at baseline | Engine process and evidence schema defined |
| Editorially reviewed positions | 10,000 target | 0 | Manual review pending |

## Policy

The CI evidence and generated manifests supersede this baseline only when an actual passing build is inspected. A successful legal move playback test certifies legal lines, **not** forcedness, uniqueness, thematic correctness, or historical attribution. A passing engine run gives bounded computational evidence, not a proof of best play.

## Open release gates

1. Execute the full ten-book build on a pinned snapshot of the CC0 source (record source hash and date).
2. Verify all 10,000 position sequences and inspect unique identities, category coverage, rating distributions, and exclusions.
3. Engine-review the entire print selection, adjudicate disagreements, and review alternative candidate moves.
4. Human-check problems and explanations; add individual editorial status fields.
5. Inspect at least first/middle/last pages of each PDF and duplex card alignment; sign the final preflight.
6. Commit final selected records and manuscripts or release them as versioned, reproducible artifacts, never as unspecific “complete” files.
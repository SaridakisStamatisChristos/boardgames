# Validation report — Run 003

10 November 2026 · Validator v3 · python-chess 1.11.2 · Author self-review only.

**Result: 2,652/2,652 registered checks pass; 0 fail.** Raw check identities/results: check_results.json. Actual counts: counts.json. Reproduce with `python tools/validate_project.py`.

## What was checked

- Architecture: 84 unique commissions, acyclic dependency order and unchanged budgets of 330,000 prose words, 300 primary games and 1,560 tasks.
- Five substantive chapter files; 61 registered structurally valid positions, exact replay-derived histories, generated SVGs and captions; all printed FENs and local file links.
- 61 worked-example records, every positive mainline/alternative in canonical SAN, and all printed PGN lines matched to registered paths.
- Thirteen whole historical-score transcriptions and their source-sequence matches; parser legality for all PGN branches, 1,145 move nodes across representations. Duplication does not inflate unique game counts.
- 84 explicit assertions: legality/notation/state/terminal cases plus new material totals, per-piece legal counts, attack rays and pinned-defense fixtures.
- Six supplied White mating strategies, all legal Black defensive branches, 32 tree nodes. Four new certificates: Immortal, Kibbey, Keres and Teed. Strategy verification is not a general best-move search.
- 88 unique exercises, exact prompt text, solution headings and bank/key/chapter mapping; playable initial-state agreement and exact new exercise FENs. Legacy unusable-en-passant normalization distinguished explicitly under ISSUE-0015.
- Run 002 preservation: all three older chapters and prior diagram/solution/game assets retain their bytes; registry prefixes and architecture retained. Complete prior ZIPs preserve every older editorial/project file.
- All 24 new SVG boards rasterized and visually inspected for legible coordinates/pieces, White-bottom orientation and diagram consistency. Standalone reading exports additionally check every board-table cell against FEN during packaging.

## Counts and claim boundaries

Narrative: 20,470 words under the unchanged documented convention; five full drafts. Current banks: 88 tasks, 61 positions, 61 examples, 13 factual whole scores and 13 teaching fragments; zero serious full-game annotations. These are actuals, not targets.

No external evaluation engine or tablebase was run. Strategic sufficiency beyond the explicitly enumerated local claims remains unverified by an evaluation engine. Evergreen/Hodges are played-line illustrations; conditional fork/discovery replies are not optimal full-position evaluations. Source authenticity and precise historical metadata are separately qualified. The saved 223,944-placement bishop-material result is preserved from Run 002; this batch did not rerun that full enumeration.

All five chapter statuses remain DRAFT_COMPLETE. Passing these checks does not imply independent review, rights clearance, whole-book completeness or publication readiness. Open tasks are in editorial/OPEN_ISSUES.md; source boundaries in SOURCES.md and chapter evidence files. Current restart: CHESS_UNIVERSALIS_RUN003_CHECKPOINT.md, Chapter 6.

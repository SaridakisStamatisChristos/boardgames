# Chess Codex Volume IV — Evidence ledger

Baseline, November 5, 2026. Maintain an append-only audit history.

| Gate | Baseline |
|---|---|
| Original strategic manuscript | In preparation |
| Source choice/licensing | Lichess January 2013 CC0 games documented |
| Real source SHA-256 | Not yet measured |
| Ten computationally defined structural themes | Designed |
| Full real-game PGN parser and feature witnesses | In development |
| Ten × 1,000 exercises | Target, **not achieved until CI passes** |
| Stockfish MultiPV plan/counterplan evidence | Planned; exact coverage must be verified |
| A4 books, solutions and cut cards | Planned |
| Original game-by-game expert analysis | Outstanding |
| Complete scholarly source audit | Outstanding |
| Physical print proof | Outstanding |

**WARNING:** a feature's presence is not a strategically best plan. Never claim that the game player's next move is optimal. Never count finite-depth engine best moves as theoretically unique. When a motive cannot be established from the board, mark it as a hypothesis awaiting editorial review.

All later updates must specify CI run ID, source SHA, actual counts, engine depth and sample coverage, PDFs and source archives that were *actually* built, and the remaining publication gates.


## Independently audited production milestone — 2026-11-05

The baseline above remains historical. It is superseded by the following **observed and independently audited** production evidence.

- Official source: Lichess CC0 January 2013 standard-rated game archive, 17,761,302 compressed bytes. Original downloaded source SHA-256: **aa40b3671fa3cf1072eb182892cd90b0e1e003a4a5943492f64b77e7f3fd1635**.
- The original full compute run is https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42073409919 . All production steps, the 10k JSONL/PDF counts and artifact upload succeeded; only its final direct main push failed when main had advanced with an independently generated monograph.
- The **successful final independently auditing and publishing workflow** is https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42074887437 . It downloaded the unchanged full build artifact (ID 13437384227), audited, rechecksummed, and committed it to main without overwriting newer commits.
- **10,000 records**: all ten books have exactly 1,000, sourced from **10,000 distinct actual game IDs and 10,000 distinct canonical FEN states**. The original run examined 12,372 source games, rejected 574 for the chosen minimum Elo and 1,796 as too short, then completed the strict theme quotas.
- **Verification:** each of the 10,000 UCI source prefixes independently replayed to its exact stored FEN; all 10,000 structural feature witnesses recomputed and matched; all 10,000 source next moves were confirmed legal; all 10,000 exported PGN records parsed and matched. All 30 PDFs parse, and all 1,000 stored two-PV engine continuations replay legally.
- **Engine sample:** Stockfish depth 12, MultiPV 2, Threads 1, Hash 64MB, **1,000 sampled positions (100 per book)**. The engine's first listed move agreed with the source historically played move in **363 of 1,000 cases**. It is invalid to extrapolate this into exact move optimality, best plan for all 10,000 positions, or human/editorial validation.
- **Distribution:** 10 A4 problem books, 10 A4 structural/evidence answer books, 10 A4 four-up duplex cut-card PDFs, 10 JSONL/PGN collections, 20 Markdown exercise/answer texts, original strategy manuscript, book-specific teaching guides, full manifest and SHA-256 audit reports.
- **Standalone original manuscript:** 14 chapters plus ten-book guides and methodology, typeset as a **17-page PDF** with searchable text and editable Markdown; successful source-conserving CI run https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42073755934 . PDF SHA-256: **7d4bcb3c48d9cc49936f545ad9e0dcad52557a610e9df53fff44f4c9fc7b90bc**.
- **Permanent archive:** [Volume IV](../editions/volume-04/README.md) on main. Committed final release ZIP SHA-256 **61d3e4cf104243d9a9d121ea9c131d7bf98888972c3c7b28a93d601cbd23d9c2**.
- **Outstanding and NOT claimed:** 9,000 positions have no Stockfish analysis in this release; 0/10,000 received individually signed-off strategic cause/counterplan commentary; source games are a rating-filtered sample, **not a curated master-game collection**. More comprehensive editorial analysis, historical model-game case studies, careful strategy-vs-tactic sorting, complete typography and physical duplex print proof and rights sign-off remain open. **Release status: computational draft**, not a scholarly critical edition.

Production + scholarly follow-ups are tracked in [issue #4](https://github.com/SaridakisStamatisChristos/boardgames/issues/4).

# Chess Codex — Volume I generated distribution

This directory holds a versioned ten-book **draft** distribution generated from the Lichess CC0 puzzle export, plus its QA manifest and SHA-256 evidence.

The 2026-11-05 production campaign processed 6,193,530 source records and first generated 10,000 unique, legally replayable exercises (1,000 per book). The selected set is deterministic for the pinned source snapshot and filter code. It is computationally validated for move legality but is **not yet an independently copy-edited, engine-complete, human-verified critical edition**.

- The ZIP file contains all ten book sets: A4 problems, solutions, duplex cards, problem text in Markdown, replayable JSONL and PGN, and checksums.
- `qa_manifest.json` records actual source hashes, population and rating-band counts, engine review scope, and outstanding publication status.
- `CONTENT_SHA256SUMS.txt` covers files inside the ZIP.
- The additional `.zip.sha256` file verifies the distribution bundle itself.

**Do not advertise the 100 sampled engine checks as 10,000 engine-validated puzzles.** Remaining engine passes, alternative-defense adjudication, per-position scholarly commentary, proofing and sign-off are explicit release gates. The original pedagogical manuscript is in [THEORY_OF_TACTICS](../../editorial/THEORY_OF_TACTICS.md).

Source: https://database.lichess.org/ ; license of database exports CC0. This distribution excludes the Stockfish binary. All publication metadata reflects the CI-generated build; no hypothetical claims should be substituted for the generated report.

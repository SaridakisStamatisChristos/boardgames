# Chess Codex IV — Complete Strategy Study Computational Draft

**Status: 10,000-position real-game strategy atlas built, independently audited, and committed (2026-11-05). Scholarly critical-edition sign-off remains outstanding.**

### Primary deliverables

- [Download the full ten-book study archive](Chess_Codex_Volume_IV_10000_Strategy_Draft.zip): 10,000 distinct original real-game board states, one per game, arranged in 10 × 1,000 structural themes; 30 PDFs, Markdown problems and solutions, replayable PGNs, full witness JSONL, the original theory text, and independent machine-audit evidence.
- [QA manifest](qa_manifest.json): game-source snapshot, per-book counts, engine settings and coverage, legal FEN witnesses and publication status.
- [Archive SHA-256](ARCHIVE_SHA256SUMS.txt): **61d3e4cf104243d9a9d121ea9c131d7bf98888972c3c7b28a93d601cbd23d9c2**.
- [Internal source and output checksums](CONTENT_SHA256SUMS.txt), including independent audit reports.
- [Standalone original theory and editorial guide (PDF)](Chess_Codex_Volume_IV_Theory_and_Editorial_Guide_Draft.pdf), 17 pages; [complete editable Markdown](Chess_Codex_Volume_IV_Theory_and_Editorial_Guide_Draft.md); [monograph checksum](MONOGRAPH_SHA256SUMS.txt).

### Exact source and reliability

Official Lichess CC0 January 2013 standard games: https://database.lichess.org/standard/lichess_db_standard_rated_2013-01.pgn.zst . Source SHA-256 **aa40b3671fa3cf1072eb182892cd90b0e1e003a4a5943492f64b77e7f3fd1635**. First 12,372 games read before filling all ten strict quotas. These are ordinary rated games after a minimum 1,200 Elo filter, not an adjudicated master games set.

10,000 distinct and legally reconstructable exercise positions, 10,000 feature witnesses and 10,000 PGN records were independently checked; all thirty PDFs parse. Engine evidence: **1,000 sampled two-PV searches at depth twelve**, 363 agreements with historically observed play and 637 differences. The remaining **9,000 have no engine evaluation**. A geometric theme does not prove a move, and a game move is not an endorsed strategy.

### Verification links

- [Full initial production](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42073409919): successful computation, but final main-push conflicted with contemporaneous monograph update.
- [Successful independent audit and archive preservation](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42074887437): all 10,000 exact route replays, FEN witnesses, PGNs, 1,000 engine PVs, 30 PDFs and checksums checked.
- [Standalone original strategy PDF CI](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42073755934): passed.
- [Research/evidence ledger](../../volume-04/PUBLICATION_LEDGER.md) and [open specialist publication gates](https://github.com/SaridakisStamatisChristos/boardgames/issues/4).

**Not peer-reviewed or final print-proofed.** Expert commentary for each example, stronger engine and model-game validation, physical duplex proof and explicit distribution licence are separate future gates.


## One-book collected reading edition

Volume IV is now also available as **one complete 4,548-page PDF** and one editable Markdown manuscript. See [Volume IV complete collected PDF](../../collected-editions/Chess_Codex_Volume_IV_Collected_Draft.pdf), [combined editable Markdown](../../collected-editions/Chess_Codex_Volume_IV_Collected_Draft.md), and the [six-volume catalogue](../../collected-editions/README.md). This is an unchanged source-preserving consolidation of the archived draft, not a human editorial approval or a final physical print proof.

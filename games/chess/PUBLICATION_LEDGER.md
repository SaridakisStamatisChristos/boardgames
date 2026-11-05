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

## Audited production milestone — 2026-11-05

The table above is the preserved **pre-build historical baseline**, not the present result. The evidence below supersedes its zero-build counts without modifying that original record.

- **Successful final workflow:** https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42056140847
- **Main branch distribution:** [Volume I archive](editions/volume-01/README.md); permanent committed ZIP, QA manifest, internal file checksums and outer ZIP checksum.
- **Source snapshot:** official Lichess CC0 puzzle CSV, 6,193,530 scanned records; SHA-256 7b0d235fa40cfd7fdb7df1fec56a96b3b6ee1496b32ed2eb05be90d0ebf94253.
- **Selected and legally replayed:** exactly 10,000 puzzles, globally unique PuzzleIds, 1,000 per book; each book has 333 foundational, 334 intermediate and 333 advanced candidates.
- **Limited engine review:** Stockfish 16 (as reported by CI), depth 12, MultiPV 2, Threads 1, Hash 64MB; 100 reviewed first moves across the ten books, **100 agreements, 0 disagreements**. Engine binary SHA-256 00628bd9c9855c1b7ff93d7f8d51b413586cdc6336fe637f9a14a61531a05aca. **Remaining 9,900 have not been independently engine-reviewed by this pipeline.**
- **Machine-readable books:** all 10 books include Markdown exercise and answer volumes, FEN/UCI/PGN/JSONL, A4 problem and answer PDFs, and print-card PDFs. Actual CI archive includes post-build SHA256SUMS.
- **Edition bundle SHA-256:** 84c00f993e4c7254d76bb62e88db4908f974d41752f63990162f57a1f17a2af0.
- **Layout:** the small CI sample's problem-page first sheet was rasterized and inspected, confirming the 8×8 white-bottom board, file/rank coordinates, readable glyphs and pagination. This sample inspection does NOT constitute final 30-PDF or duplex physical-print sign-off.
- **Publication status:** DRAFT. Expert per-position tactical annotation, best-defense adjudication, full engine review, and print preflight outstanding; no publication-ready claim is made.

The original full build at https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42054655438 was also independently inspected: 10,000 distinct JSONL IDs, exactly 1,000 PGN games per book, 1,000 textual problem entries and solutions per book, and 2,000 cut-card ID appearances per book. That earlier run preceded strict theme-filter improvements and coordinates in PDFs; the final distribution above is the authoritative revised build.

Further release work is tracked in [GitHub issue #1](https://github.com/SaridakisStamatisChristos/boardgames/issues/1).


## Volume II completed computational draft — 2026-11-05

Volume II, The Encyclopedia of Chess Endgames, now has **10,000 unique Syzygy-classified exercise records** in ten complete 1,000-exercise book sets, with source notes, the original endgame teaching manuscript, 30 printable PDFs, PGN/JSONL and move-level evidence. The final GitHub run at https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42063893767 succeeded. Permanent [Volume II archive](editions/volume-02/README.md) and detailed [Volume II evidence ledger](volume-02/PUBLICATION_LEDGER.md).

This is separate from Volume I's 10,000 legally reconstructed tactical records. **Chess Codex now preserves 20,000 machine-audited exercise records in Volumes I and II**, under DIFFERENT verification methods: Volume I legal replay plus 100 sampled engine checks; Volume II exact local Syzygy WDL for all 10,000. The second volume is not peer-reviewed or final print-proofed, and Volumes III–VI remain plans.


## Volume III exact build milestone — 2026-11-05

The *Encyclopedia of Chess Openings* joined Volumes I–II as the third full ten-book computational edition. Based on 3,865 source-named legal Lichess CC0 opening records, 10,000 route-moment exercises (1,000/book) were generated, print-proof sampled and permanently archived with a graph of 7,983 canonical nodes and 8,192 directed moves. Selected exercises represent 3,690 distinct board states, **not** 10,000 unique chess positions. The original 14-chapter instructional manuscript and ten per-book editorial guides have a separate 16-page standalone draft PDF.

Full build: https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42069394380 . Monograph: https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42070481219 . Archive and precise audit: [Volume III](editions/volume-03/README.md) / [Evidence ledger](volume-03/PUBLICATION_LEDGER.md).

**Series total:** 30,000 computationally checked exercise records across Volumes I, II and III under intentionally DIFFERENT evidence contracts: Volume I legal tactical replay with 100 sampled engine checks; Volume II 10,000 exact Syzygy WDL classifications; Volume III 10,000 legal source-route contexts with 100 sampled engine comparisons. A source next move need not be an objectively best move. All three volumes remain editorial drafts; Volumes IV–VI are planned, not claimed complete.


## Volume IV — strategy computational edition (2026-11-05)

[Volume IV](editions/volume-04/README.md), The Encyclopedia of Chess Strategy, is now preserved with ten 1,000-position books. These are **10,000 distinct real-game-derived FENs from 10,000 different Lichess CC0 games**, selected by ten independently reproducible structural-feature predicates. The independent audit passed replays of all 10,000 route prefixes, all 10,000 geometric witnesses and all 10,000 PGN exports; 30 printed PDF books parse. Stockfish depth 12, MultiPV 2 was used on **1,000** positions to compare two bounded candidates and their recorded defensive replies; the other 9,000 are mechanical structural studies only. Original theory manuscript: 17-page separate PDF, plus Markdown.

Full generation: https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42073409919 (production passes, final main push conflicted). Final independent audit and successful archive commit: https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42074887437 . More detail in [Volume IV evidence ledger](volume-04/PUBLICATION_LEDGER.md).

**Series update:** 40,000 source-backed computational exercise RECORDS across Volumes I–IV, under four different evidence contracts. This is not 40,000 uniquely solved chess positions nor 40,000 expert-edited explanations. Editorial finalization remains open; Volumes V and VI have plans but no completed manuscript or production evidence yet.


## Volume V — original ten-book historical research edition (2026-11-05)

Volume V, *The Evolution of Chess Thought*, is now a complete **ten-book original manuscript research draft** covering changing chess ideas from premodern traditions through computer and neural evaluation. Its edition includes ten 12–13-page standalone PDFs and one **62-page** anthology containing **18,205 words** (including its research appendices), preserved as an editable Markdown manuscript. The critically labelled source registry contains **25 identified historical, bibliographic and primary developer records**, with **32 evidence/claim records** and one deliberately preserved historical source contradiction. Zero original first-edition passage page pinpoints have been claimed verified.

Published and source/QA-checked in GitHub Actions https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42085733502 . Full evidence [Volume V ledger](volume-05/PUBLICATION_LEDGER.md); [permanent distribution](editions/volume-05/README.md).

**Series count:** Volumes I–IV still represent 40,000 computational exercise RECORDS under four distinct verification contracts. Volume V is a *historical research manuscript*, **not** another 10,000 machine-generated chess puzzle corpus. No increase to the 40,000 exercise total should be claimed. Volumes I–V now have original archived draft editions, with substantial editorial gates still open; Volume VI is planned.


## Volume VI — mathematics and algorithms research capstone, 2026-11-05

The sixth planned volume has now produced a complete **ten-book original draft** and **44-page** combined mathematical textbook of **16,603 words**, with explicit finite-tree proofs, source criticism, counterexamples, six distributed Python code/test/benchmark files, and an empirical evidence ledger. The official reference suite passed **15 tests** (exact startpos perft 197,281 at depth four, randomized minimax/alpha-beta equivalence, history/draw traps, abstract DAG TT flags, retrograde WDL and seeded UCT). Nine benchmark scenarios measured with 7 repetitions each on a documented CI host. Source registry: 14 named works with transparent verification limitations. Complete distribution: ten individual A4 PDFs, one omnibus PDF, Markdown, exact code and reported measurements.

CI: https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42090501954 . Permanent archive, exact SHA-256 hashes and evidence: [Volume VI](editions/volume-06/README.md) and [Volume VI ledger](volume-06/PUBLICATION_LEDGER.md).

**Series reconciliation:** all SIX planned Chess Codex volumes now have source-backed **DRAFT** editions archived in GitHub. Volumes I–IV preserve **40,000 computationally audited study/exercise records** under distinct evidence conditions. Volume V adds a separate original **18,205-word history** (its 25-source, 32-claim dossier is not page-verified scholarship). Volume VI is a separate **16,603-word technical textbook**, not additional solved chess positions. The combined record count remains 40,000; the six editions are **NOT** peer-reviewed final critical publications. Specialist review, exact historical and mathematical citations, and physical publication preflight remain open.


## Six one-book-per-volume editions — independent collation evidence, 2026-11-05

Completed and committed source-preserving digital collation into one PDF plus one Markdown manuscript for each of Volumes I–VI. [The full publishing and QA workflow passed](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42102478133); the six-volume [manifest](collected-editions/COLLECTED_EDITION_MANIFEST.json) records precise archived input SHA-256, individual component PDF page counts, source-study counts and output SHA-256.

- Volume I: **5,183 pages**, 10,000 exercises and original full solutions; source 71 digest-verified archived members.
- Volume II: **5,173 pages**, 10,000 tablebase-certified exercise records and complete solution books; 75 archived source members checked.
- Volume III: **5,030 pages**, 10,000 opening route-context study records and complete companion solutions; 86 source members checked.
- Volume IV: **4,548 pages**, 10,000 real-game strategy feature studies and complete original companion solutions; 77 source members checked.
- Volume V: **62 pages**, the preexisting complete original historical anthology reused byte-for-byte; no manufactured extra exercises.
- Volume VI: **44 pages**, the preexisting complete original mathematical textbook reused byte-for-byte; no manufactured extra exercises.

**Total:** six unified digital books, **20,040 PDF pages**, **40,000 source-backed exercise records** across the first four. Checks included **all 309 original source archive checksum entries**, source ZIP hashes, source route counts, all 20 problem/solution PDFs per exercise volume, PDF page conservation, source/editorial monographs, and a 20-file final SHA-256 manifest. The reading editions exclude only cut-card duplicates and other original machine-readable datasets, which remain accessible in the immutable original source ZIP archives. **Not** a scholarly final publication claim or a proof that every strategic/opening recommendation is best.

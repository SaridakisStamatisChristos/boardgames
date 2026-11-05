# Chess Codex — Independent Six-Volume Quality Assessment

**Date:** 2026-11-05  
**Scope:** Six consolidated PDF drafts and the original source corpora, plus historical and mathematical source gates.  
**Verdict:** **Strong technical integrity; not fully peer-reviewed or publication-ready.**

## Verified executable evidence

| Check | Observed result | Evidence |
|---|---|---|
| Six PDF/Markdown editions and their recorded checksums | PASS | [Collected editions](../collected-editions/README.md) |
| Continuous 00001–10000 study and answer numbering in each of Volumes I–IV | PASS | [Numbering workflow](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42106091309) |
| Four full corpora, 40,000 IDs/FEN/answer texts | 40,000 / 40,000 aligned | [Independent source/rules audit](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42111728393) |
| 309 original source ZIP member digests | PASS | Independent source/rules audit |
| Independent orthodox chess legal positions and move replay | 40,000 / 40,000, zero observed failures | [Python audit](verify_content.py), python-chess 1.11.2 |
| Volume I tactical continuations | 44,858 legal solution plies | Legality, **not** independently certified optimal defense |
| Volume II legal moves vs recorded Syzygy labels | 168,810 recorded legal moves checked; 250 sampled multi-ply continuations replayed | Only internal WDL-label consistency; **not** a separate Syzygy WDL/DTZ reprobe |
| Volume III named opening routes | 85,073 prefix plies and 24,524 following catalogue plies replayed | Sequence legality; **not** named-line uniqueness or best engine play |
| Volume IV real-game history | 330,828 source-prefix plies replayed | Original game-move legality |
| Volume IV geometric features | 10,000 FEN-based independent motif checks, zero geometry errors | [Geometry audit](verify_motifs.py), [CI](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42111728393) |
| Volume VI bounded reference algorithms | 15 previous unit tests passed | [Math CI](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42090501954) |

The original publication-ready flags remain false. These are original analytical/computational drafts, not a solved game or independent critical editions.

## Concrete editorial issue: strategy Volume IV

In *Central Pawn Tension and Breaks*, **249 / 1,000 positions** have at least one witnessed pawn capture of a **knight, bishop, rook or queen**; the chapter is not purely pawn-versus-pawn structural tension. Across 1,074 individual witness moves, there are **786 captures of pawns, 279 captures of non-pawns, and 9 en passant captures**. All are legal under the executed chess-rule checks. The possible problem is the **teaching classification**, not an illegal move.

**Gate:** review and recategorize/rewrite those 249 records, preserving their immutable identifiers and provenance. The full list of affected IDs is in the downloadable MOTIF_AUDIT.json artifact from [the successful audit run](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42111728393), and can be regenerated using the independent geometry script.

## Important source limitation: endgame Volume II

Only **250** records contain full verified multi-ply continuations (25 per internal book); the remaining **9,750** are intentionally marked with no queried mainline. All 10,000 contain a tablebase-derived classification, a WDL-preserving key move and recorded move-classification data. The independent audit validates FENs, legal moves, key SAN, and **agreement of the source fields with one another**, not the truth of the original tablebase labels. Independent Syzygy file provenance, WDL and DTZ re-probing remain required.

The first audit run falsely interpreted 9,750 unqueried mainlines as errors; this verifier assumption was corrected and the legal audit passed. A second verifier incorrectly rejected one valid promotion-capture UCI suffix; that was also corrected, without modifying any original exercise. Both prior CI failure histories remain visible.

## Scholarly limitations: history V and mathematics VI

- **V:** 32 registered historical claims, **zero independently verified original-edition page pinpoints**. FIDE sources also conflict: its [museum chronology](https://museum.fide.com/fide-history) reports 20 June 1924, while its [centenary account](https://www.fide.com/fide-celebrates-its-centenary-anniversary-with-a-series-of-key-events/) reports 20 July 1924. The original founding act is needed to resolve this without guessing.
- **VI:** elementary direct proofs and executable algorithms are present, but no proof assistant certified the mathematical statements; independent professional proof review and wider performance evaluation remain open.

## Required gates for a final critical edition

1. **Tactical strength, I:** independently analyze all 10,000 positions with a pinned chess engine, multi-PV alternatives and sufficiently deep defensive lines. Investigate every material disagreement; remember finite-depth evidence is not a general proof.
2. **Exact tablebases, II:** separately download/hash/probe suitable Syzygy 3–5-piece WDL/DTZ files, recheck all 10,000 roots and relevant 168,810 successors, and explicitly model 50-move conventions.
3. **Opening attribution, III:** compare the ECO/name/move-route records against the pinned original named-source revision. Do not present the source continuation as a unique best move.
4. **Strategy, IV:** independently verify the 249 category exceptions, and secure human/expert review of strategic plans. Geometrical feature correctness cannot establish plan quality.
5. **Historical citations, V:** verify every material claim to a precise original passage, date, edition and language; resolve archival contradictions transparently. The 32 registered claims are a starting set, not necessarily all claims in the narrative.
6. **Mathematical correctness, VI:** adversarial proof review, independent edge-case testing, and real checker results for explicitly formalized lemmas if pursued. No claim of general chess solution.
7. **Editorial/print, all six:** randomized blinded human exercise sampling, issue-driven repair, full citation and rights review, accessible PDF proofing and a separate physical binding strategy for the 4,500–5,200-page exercise books.

### Reproduce the audited subset

Install the pinned Python dependency chess==1.11.2, then run both repository scripts:

- python games/chess/audit/verify_content.py --out games/chess/build/independent-content-audit
- python games/chess/audit/verify_motifs.py --out games/chess/build/independent-content-audit

Both are read-only against the published originals. A green result is bounded evidence for source/replay/geometry, **not** a 100% editorial-correctness certificate.

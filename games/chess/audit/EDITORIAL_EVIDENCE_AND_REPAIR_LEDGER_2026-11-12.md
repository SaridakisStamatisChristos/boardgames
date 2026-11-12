# Chess Codex — Editorial Evidence and Repair Ledger
**Checkpoint:** 2026-11-12  
**Scope:** The forty separately published research/computational books in Volumes I–IV, with status notes for the supplementary Volumes V–VI.  
**Classification:** `TECHNICAL_AUDIT_COMPLETE / TARGETED_SCOPE_REPAIR_PUBLISHED / FINAL_EXPERT_APPROVAL_OPEN`.

## 1. Do not repeat successful work

The 2026-11-05 independently executed [full quality audit](VERIFICATION_REPORT_2026-11-05.md) and [GitHub workflow](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42111728393) are permanent completed evidence, not pending tasks to restart. They establish:

- **40,000 / 40,000** exercise records underwent independent orthodox chess legality and source/answer-metadata review.
- **309** original ZIP-member source SHA-256 checks were successful.
- **44,858** tactical continuation plies were legality-tested.
- **168,810** endgame legal moves were checked against archived move records (not an external independent Syzygy WDL/DTZ reprobe).
- **85,073** opening-prefix plies plus **24,524** following catalogue plies were replayed.
- **330,828** strategy real-game prefix plies were replayed.
- **10,000** structural strategy witnesses were independently checked, with zero observed geometric assertion failures in the source audit.
- Complete source-preserving one-book-per-volume PDFs and the 40 individual exercise+answer PDFs have been archived with SHA-256 manifests.

**Interpretation:** These checks prove bounded mechanical properties. They do not establish engine-best tactical moves, the uniqueness of opening/ending solutions, expert quality of strategy explanations, peer review, or physical print readiness.

## 2. Targeted repair executed — Volume IV Book 9

The existing [249-case independent editorial review](reviews/STRATEGY_REVIEW.md) examined the full FEN and original source IDs of the flagged Central Pawn Tension exercises. Its [source-grounded JSON verdicts](reviews/STRATEGY_249_VERDICTS.json) classified:

| Class | Count | Disposition |
|---|---:|---|
| Actual legal immediate opposing-pawn contact | 757 of 1,000 | Retain in strict pawn-tension teaching set |
| Flagged examples with **no** qualifying legal pawn contact | **243** | Reader-facing thematic **reclassification** to central pawn captures of pieces / tactical transformations |
| Flagged mixed examples with a second genuine pawn-contact witness | **6** | Retain, explicitly foreground valid opposing-pawn witness |
| Source positions/solutions changed or removed | **0** | Original 1,000 study records and archived source PDFs unchanged |

**Published repair:** The [Book 9 corrected reader PDF](../individual-books/volume-04-strategy/Book_09_Central_Tension.pdf) now contains an **8-page corrective teaching guide** followed by its complete original 448-page standalone reader content, for **456 pages** total. Each of the 249 cases has an immutable-source-ID crosswalk in [BOOK09_SCOPE_CORRECTIONS.json](../individual-books/volume-04-strategy/BOOK09_SCOPE_CORRECTIONS.json). The publisher reverified all 249 original ID/FEN correspondences against the original Volume IV archive, independently checked the full 1,000-record pawn-contact classification, and compared all original PDF page content streams before and after insertion to ensure conservation.

**2026-11-12 revised reader SHA-256:** `82921a355751ec0ddc44ebc939d3b6b797b1b30fa03155e1db7a03b89c3c9a6e`.  
**Original standalone reader SHA-256:** `9751a52ea8a1a976c8e53c6ab685e381bea8697130995b0b41049f2bf1453185`.  
**Source ZIP SHA-256 (unaltered):** `61d3e4cf104243d9a9d121ea9c131d7bf98888972c3c7b28a93d601cbd23d9c2`.

The future-generation central-pawn predicate in [volume-04/tools/features.py](../volume-04/tools/features.py) now excludes pawn captures of non-pawn pieces while retaining legal en passant. Regression tests in [test_strategy.py](../volume-04/tests/test_strategy.py) cover all three cases. The [successful 40-book GitHub workflow](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/43177648839) regenerated the source-backed 40 PDF shelf, injected the correction, ran tests and independently verified per-book sizes, PDF page totals and checksums. The [sample strategy-source workflow](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/43177648932) also passed.

**Important scope boundary:** This is a mechanically verified pedagogical **classification correction** derived from the independent review, not 243 newly authored expert annotations. The archived source ZIP and the existing six collected single-volume PDF editions remain unmodified; if updated, they must be versioned and re-hashed separately.

## 3. Evidence-based review status — keep these distinct

| Domain | Completed evidence | Open editorial or source-correction task |
|---|---|---|
| **I. Tactics** | 10,000 legal study records, independent capture/move replay and sampled depth-12 engine checks | Full MultiPV + best-defense review, defensible motif explanations and expert adjudication |
| **II. Endgames** | Original 10,000 root WDL/DTZ-labelled records and independent legality checks | Independent licensed Syzygy file verification and full re-probing, move correctness and full teaching continuations |
| **III. Openings** | Legal route replay, full records and numbered answer alignment | Exact historical ECO/name/route attribution and expert handling of transpositions, plans and best-move ambiguity |
| **IV. Strategy** | 10,000 geometric checks, 249-case scope review; **243-case reader correction now published** | Specific strategic plans/counterplans, human editorial signoff, side-to-move bias (original source corpus is all Black to move), separately versioned balanced dataset |
| **V. History** | Manuscript research draft, sourced claim registry | Original-edition passage pinpoints and historical contradiction review |
| **VI. Mathematics** | Original technical draft and finite executable tests | Independent mathematical proof checking, counterexamples and scholarly references |
| **All** | 40 separately navigable individual exercise books, solutions and hash manifests | Print proofs, licensing/rights pass and human publication sign-off |

## 4. Remaining work ranked without erasing earlier reviews

1. **P0 — Book 9 propagation and human adjudication:** ensure any *new* collected Volume IV readers carry the corrected scope notice; decide whether to keep the 243 reclassified exercises as a separately named appendix or replace them with true pawn-vs-pawn positions. Their *classification* in the standalone reader is repaired; their individual strategic value is not yet certified.
2. **P0 — Future Strategy dataset quality:** original 10,000 records are Black-to-move. A versioned White/Black-balanced corpus requires an explicitly revised selection algorithm, a fresh source run and new source-to-book crosswalk. Do **not** silently rewrite or substitute current published source IDs.
3. **P1 — Precise chess truth:** prioritize tactical best-defense disagreements, independent Syzygy re-probing, source-route validation and concrete plan/counterplan teaching notes. Review new evidence only; do not repeat the 40,000-record legal-move replay.
4. **P1 — Publication gate:** exact historical references, mathematical proof audit, human editorial and physical/accessible PDF proofs.

**State:** `TARGETED_REPAIR_1_COMPLETE` with expert and broader edition gates explicitly `OPEN`. Keep [GitHub issue #7](https://github.com/SaridakisStamatisChristos/boardgames/issues/7) open until its remaining requirements are actually completed.

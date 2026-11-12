# Chess Codex — Volume IV: Final Scope Review of 249 Strategy Concerns

**Review date: 5 November 2026.** This is a source-grounded, position-by-position review of the original 249 flagged records in Book 9, Central Pawn Tension and Breaks. It checks the published lesson definition against the actual opposing pawn contacts in each FEN. It is **not** a human expert assessment of strategic optimality.

## Verified diagnosis

| Classification | Positions | Verdict |
|---|---:|---|
| Direct captures of opposing pawns | 748 | Correct category |
| En passant (captures of opposing pawns) | 9 | Correct category |
| Pawn captures a non-pawn and no direct pawn-versus-pawn central contact | **243** | **Outside the chapter's stated narrow definition** |

**243 of the 249 flagged examples need editorial action.** The other **6 of 249** also contain a genuine pawn-vs-pawn witness and should be retained with the pawn witness foregrounded. Thus **757 of 1,000** Book 9 exercises satisfy the published direct pawn-contact criterion, while **243 do not**.

Across the original 249 flags there are 279 pawn-on-piece capture witnesses: 147 knights, 100 bishops, 17 rooks, 15 queens. Of the 243 narrowly misclassified positions, 144 have the pawn-on-piece capture as the historically played move; 99 list a legal capture that the original player did not make. All were judged legally valid by the independently executed chess-rule audit. A pawn capturing a piece may be a sound tactical or strategic transformation, but it is not automatically proof of pawn-versus-pawn tension.

The Book 9 editorial note defines central pawn tension by a central-file pawn legally capturing an **enemy pawn** or unresolved pawn contact. However the detector in volume-04/tools/features.py tests **any legal central-file pawn capture**, including captures of pieces. This is the specific mismatch. The central-file contact review was independently repeated from all 249 archived FENs.

## Six original flags that should be retained

| Book-wide ID | Source ID | Pawn-versus-pawn contact witness |
|---|---|---|
| 08170 | ST-1a49b5c6c9817165dabd | d5→e4, e4→d5 |
| 08340 | ST-ae737889e75f9a210b84 | d4→e3, e3→d4 |
| 08565 | ST-55be52ea83e712fb7cb4 | e6→d5, d5→e6 |
| 08572 | ST-96609c5c3024c860d25a | d6→e5, f6→e5, e5→d6, e5→f6 |
| 08839 | ST-c80c06a7fd6cf2a3338f | d5→e4, e4→d5 |
| 08866 | ST-7fe47bc7f7e3e66e2dca | d4→c3, c3→d4 |

These six can remain in Book 9. Their answers must explicitly use the pawn-to-pawn witness rather than presenting the pawn-on-piece capture as sufficient evidence.

## Additional corpus-wide issue: only Black to move

Every one of the 10,000 original Volume IV records is **Black to move**. Inspection of volume-04/tools/build_strategy.py found the selection filter **ply%4==0**, which only considers positions immediately before Black moves. The sample has no White-to-move exercises. This materially limits representativeness, even though each recorded move and board is legal.

All 10,000 original human chess explanations are explicitly marked **pending**. Only 1,000 positions have the published, limited depth-12 MultiPV Stockfish analysis and 9,000 have no engine analysis. Structural-witness printouts are not substitute human-reviewed plans and defensive counterplans.

## Recommended repair with provenance preserved

1. For **243**: chess-editor review to either place the position in a clearly named section on central pawn captures of pieces and tactical transformations, or replace it with a genuine pawn-vs-pawn tension example. Do not call an otherwise legal capture an error or losing move without separate analysis.
2. For **6**: retain in the original section, placing the pawn-on-pawn evidence first; list the piece capture only as an alternative tactical option.
3. For a future versioned volume build: change the Book 9 predicate to require an enemy **pawn on the destination** or a legal en passant pawn capture. Add a balanced sampling scheme that explicitly selects both sides to move.
4. Build genuine plan/counterplan explanation and independent engine context before issuing a critical teaching edition. Preserve immutable original source IDs, game URLs and evidence in a revision crosswalk.

No original book PDF, original ZIP archive, study ID, or GitHub canonical collected book was changed by this review.

## Evidence

- [All 249 exact source IDs, FENs and verdicts](STRATEGY_249_CASEBOOK.md)
- [Original independent source rule and 279 witness tally](../evidence/MOTIF_AUDIT.json)
- [Reproducible original independent geometry checker](../verify_motifs.py)
- [Earlier legal move/replay verification](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42112461558)
- [Open editorial gate](https://github.com/SaridakisStamatisChristos/boardgames/issues/7)

**Evidence label:** independently checked static board geometry and source provenance, *not* professional review of 243 individualized strategic plans.

## Post-review correction checkpoint — 12 November 2026

The original 5 November case-by-case review **has now been applied to the separately published reader** for Volume IV Book 9, not to its immutable source ZIP. A newly inserted 8-page corrective guide precedes all the original problems and solutions in [the 456-page revised reader](../../individual-books/volume-04-strategy/Book_09_Central_Tension.pdf).

- All 249 reviewed immutable source IDs and FENs matched the original Book 9 JSONL archive.
- The 243 unsupported cases have a published reader-facing reclassification as central pawn-on-piece capture/tactical-transformation examples.
- The six mixed cases retain explicit legal opposing-pawn capture witnesses.
- Independently measured qualifying legal pawn-on-pawn contact: 757 / 1,000 source positions.
- All 448 pages from the immediately prior individual book are content-preserved; 8 correction-index pages were inserted.
- The source predicate now excludes captures of knights/bishops/rooks/queens from the pawn-vs-pawn theme; regression tests passed.
- GitHub Actions [40-book repair workflow](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/43177648839) succeeded. [Machine-readable corrected crosswalk](../../individual-books/volume-04-strategy/BOOK09_SCOPE_CORRECTIONS.json) and [consolidated repair ledger](../EDITORIAL_EVIDENCE_AND_REPAIR_LEDGER_2026-11-12.md).

**This does not constitute per-position expert strategic approval.** The original all-Black sampling bias, 243 human plan/counterplan adjudications and the need for a separately versioned correction to the *collected* Volume IV PDF remain open.

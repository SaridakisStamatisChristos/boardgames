# Chess Codex — Volume IV
## The Encyclopedia of Chess Strategy

A source-grounded, ten-book positional-strategy laboratory. It studies **structure, constraints, strategic alternatives, and the limits of chess-engine evidence** through legally reconstructed real-game middlegame positions. The original theory manuscript is in [editorial/THEORY_OF_STRATEGY.md](editorial/THEORY_OF_STRATEGY.md).

### Source contract

Source: official [Lichess open database](https://database.lichess.org/), **standard rated games, January 2013**. The file [lichess_db_standard_rated_2013-01.pgn.zst](https://database.lichess.org/standard/lichess_db_standard_rated_2013-01.pgn.zst) contains 121,332 games and is published under **CC0**. A full SHA-256 digest is recorded when the actual stream is fetched. Game moves and ratings are historical observed data, NOT master-level recommendations; the catalogue does not claim the selected games were played by masters.

### Books

| Book | Evidence-defined structural question |
|---|---|
| 01 | Isolated pawns: which pawn lacks adjacent-file support? |
| 02 | Doubled pawns: which file contains a structural duplication? |
| 03 | Passed pawns: which pawn has no opposing pawns ahead on its file or adjacent files? |
| 04 | Wing majorities: where is a relative pawn-count imbalance? |
| 05 | Rook files: which rook occupies an open or semi-open file? |
| 06 | Knight outposts: which advanced knight is pawn-supported and immune to attacks by enemy pawns? |
| 07 | Bishop-pair imbalance: which side retains both bishops while the other does not? |
| 08 | King shelter: which king has weakened immediate pawn coverage? |
| 09 | Central pawn tension: which central pawn captures are structurally possible? |
| 10 | Pawn islands: how fragmented is each side's pawn structure? |

A structural theme is an **objective feature under a disclosed algorithm**, not proof of a good plan. Every exercise has an explicit FEN, side to move, real-game provenance, reproducible feature evidence and a question about plans and counterplans. For engine-analysed positions, the solution includes **at least two scored candidates and the defending continuation where available**, at a disclosed finite depth. For unanalysed positions, a factual, labeled observation is printed—not a fabricated best move. The original player's next move is a historical observation, not an editorial endorsement.

### Release architecture

Target: 10 × 1,000 real-game-derived strategic study records (10,000 total), each legally replayed. Attempt at most one position per game per theme, and globally unique canonical FEN state keys across the entire release, if the eligible dataset permits. Keep all rejections, eligibility counts, source SHA-256 and selected-record IDs in a QA manifest. Do not assert any target count before a successful real run.

Build outputs: ten A4 problem books, ten answer books, ten four-up duplex cut-card PDFs, PGN/JSONL/Markdown, source and engine evidence, model-plan prompts, original monograph, table of contents, source checksum and release manifest. Production CI is [.github/workflows/chess-strategy.yml](../../../.github/workflows/chess-strategy.yml); full attribution and limitations are in [SOURCES_AND_METHOD.md](SOURCES_AND_METHOD.md).

### Reproduction

    python -m pip install -r games/chess/requirements.txt
    python games/chess/volume-04/tools/build_strategy.py --target-per-book 2 --out games/chess/build/strategy-sample
    python -m unittest discover -s games/chess/volume-04/tests -v

The full pipeline requires a network connection to fetch the source snapshot, or an existing explicitly supplied local .pgn.zst path. A failed download or incomplete corpus fails the build; it is not replaced silently by synthetic examples.

**Release category:** computational draft until independently specialist-reviewed strategic explanations and comprehensive print proofing are completed.


## Verified proof-build milestone (2026-11-05)

The first real-world Github Actions sample run succeeded: https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42073254666 . It obtained the actual CC0 monthly chess-game archive, found **two eligible strategic positions per book (20 total)** from **20 distinct games and 20 distinct canonical positions**, sampled **ten** two-PV Stockfish comparisons at depth eight, and rendered **30 PDF files** successfully. This proves the end-to-end small sample, not publication readiness.

The subsequent commit bearing the full-build trigger executes the **1,000-per-book** target and asks Stockfish for **100 depth-12 two-PV comparisons per book**, distinct from the remaining records that only have source-move and geometric evidence. The authoritative completed counts will be written to the QA ledger only after that production run finishes.

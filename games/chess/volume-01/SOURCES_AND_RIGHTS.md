# Volume I — provenance, rights and bibliography

## Puzzle source

Lichess, **Open Database**, puzzles download: https://database.lichess.org/lichess_db_puzzle.csv.zst

Source field names: \`PuzzleId,FEN,Moves,Rating,RatingDeviation,Popularity,NbPlays,Themes,GameUrl,OpeningTags,DailyDate\`. The Lichess open database states that its database exports are **CC0**. The snapshot date, size and full SHA-256 must be recorded in each reproducible build. Licensed puzzle-record metadata does not authorize copying other people's book annotations or page designs.

Critically, the Lichess record FEN is the board **before** its first move; the first supplied UCI move is the move played to *reach* the reader-facing puzzle. The solver's line starts at the second supplied move. The builder validates this distinction and derives SAN only by legal replay.

## Software

- python-chess, https://python-chess.readthedocs.io/ (move legality, FEN, SAN and PGN); license GPL-3.0-or-later, distributed only according to dependency terms.
- Stockfish, https://stockfishchess.org/ (finite-depth engine review). Record binary version, hash, Threads, Hash, depth, MultiPV, limit and date. Stockfish is GPL-licensed; do not silently bundle its binary.
- zstandard Python bindings for streaming source decompression.
- ReportLab for programmatic PDF rendering.

## Background reading (bibliographic context, not reproduced)

- Emanuel Lasker, *Lasker's Manual of Chess* (first published 1925; editions differ).
- Alexander Kotov, *Think Like a Grandmaster* (1970; translation and edition vary).
- Max Euwe and Hans Kramer, *The Middlegame* (multiple parts and editions).
- John Nunn, *Secrets of Practical Chess* (1998).
- Mark Dvoretsky, *Dvoretsky's Analytical Manual* (2008).
- Yasser Seirawan with Jeremy Silman, *Winning Chess Tactics* (1992; later editions).

These are suggestions for interpretive comparison only. No pinpoint citation or source-dependent claim is asserted without inspection of the specified edition.

## Original contribution and publication status

The Codex's pedagogical commentary, code and layout are original. A label such as “scholarly quality” is a **target** requiring specialist review; it is not established by automatic generation. Distribution licensing for these original elements should be selected before public release. The repository is currently private.
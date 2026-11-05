# Chess Codex

A six-volume, evidence-first library of chess instruction, positions, algorithms, and the intellectual history of the game.

**Status (2026-11-05):** All **six planned volumes now have archived research/computational drafts**. Volumes I–IV contain 40,000 exercise records under four different computational contracts; Volume V is an 18,205-word original historical research draft; Volume VI is a 16,603-word mathematical/algorithmic textbook with 15 passing executable tests and 11 PDFs. **These are not six peer-reviewed, publication-ready critical editions.** See the [publication ledger](PUBLICATION_LEDGER.md).

## Volumes

1. **[The Encyclopedia of Chess Tactics](volume-01/README.md)** — ten books of 1,000 exercises (target: 10,000); patterns, calculation, complete solutions, and independent card decks.
2. **[The Encyclopedia of Chess Endgames](volume-02/README.md)** — elementary to theoretical endings, practical technique, tablebase-certified positions.
3. **[The Encyclopedia of Chess Openings](volume-03/README.md)** — repertoire-neutral theory, transpositions, strategic explanations, move-order audits.
4. **[The Encyclopedia of Chess Strategy](volume-04/README.md)** — pawn structures, imbalances, prophylaxis, planning, and conversion.
5. **[The Evolution of Chess Thought](volume-05/README.md)** — intellectual history, primary texts, schools of play, historical evidence.
6. **[The Mathematics and Algorithms of Chess](volume-06/README.md)** — game trees, combinatorics, evaluation, search, retrograde analysis, and reproducibility.

## Editorial guarantees

Every published position must have a reconstructable legal FEN, a precisely specified side to move, a replayable solution (UCI plus SAN/PGN), and provenance. Analyses must distinguish an engine's finite-depth result from a mathematical proof. Tactical motif labels from an external dataset are **hypotheses**, not human editorial verification. We publish the source reference, engine/version/depth, and all exceptions and QA status.

Manuscripts are original writing. No scans, annotated explanations, or copyrighted problem collections are redistributed without explicit rights. The initial puzzle-source pipeline uses the [Lichess open database](https://database.lichess.org/), which describes its database exports as CC0; individual generated essays and editions are subject to separate project licensing decisions.

## How to build

From this directory:

1. Install requirements: \`python -m pip install -r requirements.txt\`.
2. Run tests: \`python -m unittest discover -s tests -v\`.
3. Build an evaluation edition from the official Lichess database: \`python tools/build.py --source https://database.lichess.org/lichess_db_puzzle.csv.zst --count-per-book 100 --out build/demo\`.
4. Build the target ten-book edition: \`python tools/build.py --source https://database.lichess.org/lichess_db_puzzle.csv.zst --count-per-book 1000 --out build/full\`.
5. Optional engine review: pass \`--engine /usr/games/stockfish --depth 14 --engine-limit 0\` for all selected puzzles; records with discrepancies are flagged for review.

Run the GitHub Actions Chess Codex workflow to produce PDFs, data, QA reports, and printed-card files as downloadable workflow artifacts. Publication is gated on its checks, and human/editorial validation is still required.

## Directory structure

- \`editorial/\`: original tactical pedagogy and publishing specification.
- \`volume-01/\`: Volume I books, source attribution, design and build input.
- \`tools/\`: reproducible data ingestion, legal verification, PGN/Markdown/PDF/card generation.
- \`tests/\`: position/solution and publication-contract checks.
- \`PUBLICATION_LEDGER.md\`: actual verified state and outstanding release work.

Existing Solitaire Chess and Katamino projects in this repository remain separate and unchanged.
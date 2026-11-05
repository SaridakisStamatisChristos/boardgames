# Chess Codex — Volume III: The Encyclopedia of Chess Openings

A source-faithful, repertoire-neutral library of chess-opening names, legal continuations, move-order transpositions, structural questions and bounded computational analysis.

**Source:** lichess-org/chess-openings, CC0 dedication, pinned commit 3fd6ce992679e4d991a6bb4dade71f2b826c568a. Input files are a.tsv through e.tsv. Initial confirmed source census: **3,865 entries**, distributed as A=823, B=781, C=1,250, D=644, E=367. These are records, not unique chess positions.

## Ten-book architecture

| Book | ECO | Source records | Intended instructional emphasis |
|---|---|---:|---|
| 01 | A00–A49 | 650 | Irregular first moves and flank play |
| 02 | A50–A99 | 173 | Queen-pawn and Indian-system move orders |
| 03 | B00–B49 | 621 | Semi-open defenses |
| 04 | B50–B99 | 160 | Sicilian branching and transpositions |
| 05 | C00–C49 | 827 | French and king-pawn structures |
| 06 | C50–C99 | 423 | Classical open games and Spanish systems |
| 07 | D00–D49 | 474 | Queen-pawn and Queen's Gambit structures |
| 08 | D50–D99 | 170 | Deep queen-pawn theory and counterplay |
| 09 | E00–E49 | 220 | Catalan and Nimzo-related structures |
| 10 | E50–E99 | 147 | Nimzo and King's Indian branches |

## Distinct outputs and what they mean

The completed draft contains **10,000 legally verified route-moment practice entries**, 1,000 per book (verified by CI 42069394380). Each is a specific named source line plus a ply on that line plus its next legally replayed move. This is **not** a claim of 10,000 distinct FEN positions, named openings, or objectively best moves: identical board states, and even edges, may appear on different source-defined opening routes. Their multiplicity must be explicitly recorded in the manifest.

The build also produces the entire named-source opening catalogue, a canonical transposition graph, move-order indices, ten A4 exercise books, ten A4 answer books, ten printable cut-card PDFs, per-book JSONL and PGN, SHA-256 manifests, and an original explanatory manuscript.

A source-listed continuation is the move leading toward the *target named variation* on that record. It is **not necessarily the only correct legal move, the best move, or a theorem about opening soundness**. The exact named opening belongs to its terminal position; a precursor should be described as "on the way to" that opening.

## Verification

- Source pin and CC0 licence; SHA-256 for all five TSV files.
- Parse complete PGN with python-chess, reject parser errors, verify legal moves and derived SAN/UCI.
- Canonical position equivalence from board occupancy, side to move, castling rights, and *legal* en-passant state. Distinct route histories may enter one graph node.
- Preserve all competing named routes and their next moves at shared positions.
- Independent Stockfish analysis only for a stated, bounded sample; source–engine disagreement is evidence, not an instruction to fabricate a stronger claim.
- Print/PDF validation and human scholarly editing are **separate release gates**.

## Reproduction

From the repository root:

    python -m pip install -r games/chess/requirements.txt
    python games/chess/volume-03/tools/fetch_openings.py --out games/chess/build/opening-source
    python -m unittest discover -s games/chess/volume-03/tests -v
    python games/chess/volume-03/tools/build_openings.py --source-dir games/chess/build/opening-source --target-per-book 1000 --out games/chess/build/openings-full

The optional engine stage accepts --engine, --depth, and --engine-per-book. Production CI is .github/workflows/chess-openings.yml. A reproducible manuscript is at editorial/THEORY_OF_OPENINGS.md and the live audit is PUBLICATION_LEDGER.md.

**Status at architecture creation:** manuscript and publisher preparation; no full edition is called complete before real CI evidence.


## Verified distribution and current release status

The full 10,000-route edition is permanently preserved in [Volume III editions](../editions/volume-03/README.md); it is supported by 3,865 legally parsed source records, 3,690 distinct selected canonical positions, and 5,574 selected source-transition edges. See [the 2026-11-05 evidence ledger](PUBLICATION_LEDGER.md) for source and archive hashes, total source graph metrics and sample engine discrepancies.

A **standalone, 16-page original theory-and-editorial-guide PDF** and full Markdown are preserved alongside the main edition, from the successful independent documentation workflow. Neither document nor the exercise corpus is yet a human-approved scholarly critical edition.

# Chess Codex

A six-volume, evidence-first library of chess instruction, positions, algorithms, and the intellectual history of the game.

**Status (2026-11-05):** All **six planned volumes now have archived research/computational drafts**. Volumes I–IV contain 40,000 exercise records under four different computational contracts; Volume V is an 18,205-word original historical research draft; Volume VI is a 16,603-word mathematical/algorithmic textbook with 15 passing executable tests and 11 PDFs. **These are not six peer-reviewed, publication-ready critical editions.** See the [publication ledger](PUBLICATION_LEDGER.md).

## Forty individual chess books — November 12, 2026

**[Browse all 40 standalone PDFs individually](individual-books/README.md)**. Every one of the 40 original exercise books is now a separately downloadable PDF, combining its original 1,000 study problems and exact companion solutions in a single file with a clearly marked new cover. The original source ZIPs and six collected editions are unchanged.

| Collection | Individual books |
|---|---|
| Tactics | [10 separately downloadable PDFs](individual-books/volume-01-tactics/) |
| Endgames | [10 separately downloadable PDFs](individual-books/volume-02-endgames/) |
| Openings | [10 separately downloadable PDFs](individual-books/volume-03-openings/) |
| Strategy | [10 separately downloadable PDFs](individual-books/volume-04-strategy/) |

The [40-book SHA-256 manifest](individual-books/SHA256SUMS.txt) and [source audit metadata](individual-books/MANIFEST.json) provide provenance, counts, and preserved page inventories. All 40 are research/computational drafts, pending specialist review. The original standalone PDFs retain their source-book numbering; use the six collected volumes for cross-book continuous 00001–10000 numbering.

## Volumes

1. **[The Encyclopedia of Chess Tactics](volume-01/README.md)** — ten books of 1,000 exercises (target: 10,000); patterns, calculation, complete solutions, and independent card decks.
2. **[The Encyclopedia of Chess Endgames](volume-02/README.md)** — elementary to theoretical endings, practical technique, tablebase-certified positions.
3. **[The Encyclopedia of Chess Openings](volume-03/README.md)** — repertoire-neutral theory, transpositions, strategic explanations, move-order audits.
4. **[The Encyclopedia of Chess Strategy](volume-04/README.md)** — pawn structures, imbalances, prophylaxis, planning, and conversion.
5. **[The Evolution of Chess Thought](volume-05/README.md)** — intellectual history, primary texts, schools of play, historical evidence.
6. **[The Mathematics and Algorithms of Chess](volume-06/README.md)** — game trees, combinatorics, evaluation, search, retrograde analysis, and reproducibility.

## Completed independent audits and targeted editorial repairs (12 November 2026)

The 40 individual books have already passed large-scale [independent chess legality and source-integrity audits](audit/VERIFICATION_REPORT_2026-11-05.md). The [editorial repair ledger](audit/EDITORIAL_EVIDENCE_AND_REPAIR_LEDGER_2026-11-12.md) distinguishes completed technical review, the now-published 243-case Book 9 thematic correction, and the remaining expert/editorial sign-off gates. The [revised standalone Strategy Book 9](individual-books/volume-04-strategy/Book_09_Central_Tension.pdf) includes its correction index without changing the original 1,000 exercise and answer pages. Do not describe the collection as unreviewed or as fully expert-approved.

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

## Collected single-book editions — 5 November 2026

The original ten internal books in each volume have been brought together into **one complete searchable PDF and one editable Markdown manuscript per volume**. The four exercise volumes retain all **40,000** original study records and their ten complete answer books each, following their theory sections. No exercise PDFs, original positions, or solutions were selectively omitted; the printable cut cards remain in the original source archives.

| Volume | Book | PDF pages | One-book editions |
|---|---|---:|---|
| I | The Encyclopedia of Chess Tactics | 5,183 | [PDF](collected-editions/Chess_Codex_Volume_I_Collected_Draft.pdf) · [Markdown](collected-editions/Chess_Codex_Volume_I_Collected_Draft.md) |
| II | The Encyclopedia of Chess Endgames | 5,173 | [PDF](collected-editions/Chess_Codex_Volume_II_Collected_Draft.pdf) · [Markdown](collected-editions/Chess_Codex_Volume_II_Collected_Draft.md) |
| III | The Encyclopedia of Chess Openings | 5,030 | [PDF](collected-editions/Chess_Codex_Volume_III_Collected_Draft.pdf) · [Markdown](collected-editions/Chess_Codex_Volume_III_Collected_Draft.md) |
| IV | The Encyclopedia of Chess Strategy | 4,548 | [PDF](collected-editions/Chess_Codex_Volume_IV_Collected_Draft.pdf) · [Markdown](collected-editions/Chess_Codex_Volume_IV_Collected_Draft.md) |
| V | The Evolution of Chess Thought | 62 | [PDF](collected-editions/Chess_Codex_Volume_V_Collected_Draft.pdf) · [Markdown](collected-editions/Chess_Codex_Volume_V_Collected_Draft.md) |
| VI | The Mathematics and Algorithms of Chess | 44 | [PDF](collected-editions/Chess_Codex_Volume_VI_Collected_Draft.pdf) · [Markdown](collected-editions/Chess_Codex_Volume_VI_Collected_Draft.md) |

The single-volume digital books are very large for I–IV (4,548–5,183 pages each); a physical binding would require separate print-volume engineering and is **not** represented as print approved. The published [independent publisher CI](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42102478133) checked every original source archive hash, each SHA256-listed source member (309 in total), the ten 1,000-study datasets per volume, every original PDF page, exact output page conservation, and all 20 final-file checksums. Volume V and VI retain their already coherent original single-book PDFs and editable manuscripts **bit for bit**.

[Browse the six collected editions and audit metadata](collected-editions/README.md). All six remain *drafts*, not final specialist peer-reviewed or physically print-proofed books.

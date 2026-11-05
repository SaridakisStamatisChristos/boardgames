# Chess Codex — critical edition plan

**Six volumes; no volume may be called finished on the strength of its projected exercise count.**

| Volume | Distinctive question | Proposed research / verification corpus | Final reader-facing assets |
|---|---|---|---|
| I — Tactics | Why does a forced sequence work, and how can the reader find it? | CC0 real-game puzzles; legal playback; calibrated engine comparison | Ten teaching books, exercise books, solutions, printable cards |
| II — Endgames | What is won, drawn, or lost, and by which exact technique? | Syzygy tablebase where applicable; legal examples; named studies only when rights permit | Reference atlas, progressive exercises, rigorous keys |
| III — Openings | Which moves are justified by theory, structure, and verified transpositions? | ECO-like classification with attribution; Lichess opening names; legal UCI transposition graph; selective engine studies | Opening encyclopedia, variation diagrams, thematic indices |
| IV — Strategy | How should evaluation and long-term planning interact? | Carefully annotated freely licensed games, evaluation snapshots, multi-candidate comparison | Essays, structural exercises, plan-vs-plan workbooks |
| V — Evolution | How did players argue about chess across periods and cultures? | Primary bibliographies; dated documents; contested claims stated as contested | Scholarly history with source notes and annotated case studies |
| VI — Mathematics | What can formally be proven, computed, or bounded? | Mathematics, algorithms, reproducible code, test cases, performance measurements | Formal textbook, algorithm notebook, reproducibility appendix |

## Cross-volume identity

The permanent unit of reference is an immutable puzzle/position ID. The source position, player to move, solution line, license/source URI, analysis evidence, and editorial commentary have distinct fields. Multiple puzzles may share a geometric motif without being duplicates.

## House style

Every position caption specifies who moves, not just who appears to have the advantage. A solution includes the defender's *most relevant* reply, not a cooperative sequence mistaken for forced play. SAN is written from legal move generation; UCI is the lossless canonical move representation. An evaluation at depth 14 means only a depth-14 evaluation, not certainty. Contradictory evidence remains visible in the QA ledger.

Book production is modular: markdown/PGN/CSV/JSONL sources; page-numbered PDF problems; separate solutions PDF; print-ready cut cards; manifest with SHA-256 checksums. Fonts are embedded through the renderer where legally available, not distributed separately.

## Authorial and scholarly notes

The Codex is a new instructional work, not a reproduction of earlier commercial tactical anthologies. Reading-list entries are sources for contextual intellectual history, not claims that protected diagrams, chapters, or original notes can be reprinted. Original analytical claims require independent checking. Historic controversies and exact attribution in Volumes V and VI must be separately documented.

## Milestones and honest labels

- **Architecture complete:** scope, structure, style, editorial QA and reproducibility contract exist.
- **Data validated:** all selected position/solution sequences pass legality and duplicate tests.
- **Engine reviewed:** engine evidence exists for each claimed reviewed position, with documented parameters and disagreement queue.
- **Editorial reviewed:** a human has confirmed motif, ambiguity, explanatory accuracy, and clue quality.
- **Publication ready:** source, print layout, license notes, typography, proof sheets, checksum manifest and editorial review all pass.

These are separate gates, not interchangeable labels.
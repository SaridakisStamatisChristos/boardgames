# Chess Codex IV — independent promotion request

Production source workflow: https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42073409919

The source workflow successfully constructed all 10,000 positions, verified real-game and canonical-FEN uniqueness, passed its 30-PDF smoke tests and published artifact 13437384227 (chess-codex-iv-10000-structural-studies-draft). Its final main-branch commit conflicted with a concurrently archived original monograph; the computational evidence and artifact are intact.

Promote that **already built** distribution using a fresh main checkout, run the separate complete PGN/feature/PV/PDF SHA audit, preserve all source and manuscript commits, and commit the final artifact and audit. Do not rerun expensive Stockfish production or change the generated data. Publication status remains computational draft.

This file is also the dispatch marker for .github/workflows/chess-strategy-promote.yml.

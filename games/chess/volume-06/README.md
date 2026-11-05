# Volume VI — The Mathematics and Algorithms of Chess

**Sixth and final volume of the Chess Codex. Formal executable textbook, independent research draft.**

Volume VI is intentionally different from the four preceding computational exercise atlases and the historical Volume V. It is a mathematically precise **ten-book algorithm curriculum** with a reference implementation, test suite, benchmark harness, counterexamples and reproducible source artifacts.

## Ten books

1. **Chess as a Formal State Machine** — legal state, rights, history-dependent draw status, FEN and terminal conditions.
2. **Counting and Exploring Game Trees** — perft, exact small-depth counts, branching estimates, game trees versus transposition graphs.
3. **Minimax and Alpha-Beta** — finite-horizon zero-sum recursion, fail-high bounds, proof, worst/best case and small exact oracles.
4. **Transposition Tables and Hashing** — Zobrist coding, key collisions, bound flags, depth validity, history dependence and replacement.
5. **Iterative Deepening and Quiescence** — move ordering, principal variations, the horizon effect, safe capture-only extensions and limitations.
6. **Evaluation Functions and Calibration** — material, mobility, king safety, scoring conventions, evaluation error and NNUE.
7. **Retrograde Analysis and Exact Endgames** — finite acyclic games, fixed points for cyclic games, WDL/DTZ and 50-move rules.
8. **Monte Carlo Planning and Learned Chess** — UCT/PUCT, tree sampling, self-play, stochastic statistics and proof limits.
9. **Opening Graphs and Transposition Algebra** — opening prefixes, state equivalence, multigraphs, move orders and narrative provenance.
10. **Reproducibility, Testing and Algorithmic Limits** — counterexample-guided engineering, differential reference search, baselines, performance and generalization.

## Proof and execution contract

- A claim called a theorem must include a complete human-checkable proof with assumptions; executable tests are evidence but not a replacement for proofs.
- Generalized n×n chess complexity is **not** conflated with the unknown exact game-theoretic value of standard fixed 8×8 chess.
- Exact minimax at finite depth is exact **with respect to its specified leaf evaluator and terminal convention**, not a solution to chess.
- The reference algorithms use **python-chess 1.11.2 as a rules oracle** and also test abstract finite-game trees to avoid coupling all correctness arguments to evaluation heuristics.
- Alpha-beta bounds, transposition table flags, repetition and fifty-move claims, and unproven machine-evaluation claims are explicitly separated.
- Board-position equivalence used for an opening graph is **not** interchangeable with full search equivalence when draw rights or history differ.
- The test suite reports perft known examples, a differential minimax/alpha-beta comparison, deterministic adversarial cases and recoverable errors.
- Benchmarks report actual sample count, order, warmups, median/p95, environment and dependency versions, with no assertions of SOTA chess-playing strength.

## Architecture

- [Ten original theoretical manuscripts](books/)
- [Executable algorithms](algorithms/)
- [Deterministic correctness suite](tests/)
- [Benchmarks and reproducibility](benchmarks/)
- [Reference/claim registry](research/SOURCES.json)
- [Proof obligations and documented counterexamples](research/PROOFS_AND_LIMITS.md)
- [Evidence ledger](PUBLICATION_LEDGER.md)
- [Verified full ten-book PDF/Markdown/source-and-benchmark edition](../editions/volume-06/README.md)

**Not claimed:** complete formally verified game-theoretic value of chess, SOTA move selection, comprehensive human scholarly peer review or a complete chess engine implementation. All verified milestones are recorded only after execution.


**Full publisher build succeeded:** [GitHub Actions #42090501954](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42090501954). Ten 5–6-page book PDFs, a 44-page complete omnibus PDF, full 16,603-word editable Markdown, six executable Python files, fourteen source records and nine measured benchmark workloads were independently checked. The details and open gaps are in the [evidence ledger](PUBLICATION_LEDGER.md). Historical first-publication status preserved; human scholarly review and formal machine proofs remain open.

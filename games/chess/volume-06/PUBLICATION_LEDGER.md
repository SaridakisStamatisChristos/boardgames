# Chess Codex VI — publication and evidence ledger

Baseline 2026-11-05 (append-only).

| Deliverable | Initial status |
|---|---|
| Ten-book mathematical curriculum | Planned |
| 14 verified source/catalogue and software records | Initial structured registry |
| Mathematical proofs and counterexamples | Draft stage |
| Chess-rule search and game-tree algorithms | Development stage |
| Independent tests against legal move oracle | Pending CI |
| Perft and bounded adversarial differential tests | Pending CI |
| Reproducible benchmark environment and measurements | Pending CI |
| Ten PDF books and full Markdown + omnibus | Pending |
| Complete sources, checksums and GitHub archive | Pending |
| Human scholarly/code review, reproducible performance independently replicated | Pending |
| Formal proof assistant checking | Not claimed |
| Chess solved / SOTA chess engine | Not claimed |

Only measured CI runs and the exact archive file's SHA-256 may promote the status. Verified finite-horizon minimax is not a game-theoretic solution of chess.


## Verified ten-book research edition milestone — 2026-11-05

This section APPENDS evidence to the original baseline. The original pending statuses above remain an accurate historical snapshot, not the current condition.

- **First executable reference CI PASS:** https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42088116545 . Known starting-position perft through depth four, finite-horizon minimax/alpha-beta comparisons under multiple deterministic orderings, history-sensitive threefold and 50/75-move counterexamples, randomized DAG oracle/TT comparisons, retrograde WDL and seeded toy-tree UCT verified.
- **Complete publisher CI PASS:** https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42090501954 , executed **15 passing unittest tests** plus a fresh 7-repetition perft/search benchmark suite, then built and independently rechecked the full ten-book distribution: all 11 PDFs parsed, representative first/middle/last pages contained extractable text, original manuscript count matched 10, complete SHA-256 registry **38 separate files** exactly matched every archived file.
- **Written books:** ten original mathematical manuscripts, and a complete **16,603-word** Markdown anthology incorporating the source bibliography, benchmark report and proof/refutation appendices; print edition **44 pages**, plus ten separate **5–6-page** book PDFs. These are substantive *draft textbooks*, not final peer-reviewed monographs.
- **Open-source teaching code:** six distinct Python files distributed (four algorithms, one differential test suite and one benchmark harness). The algorithms implement legal perft, history-aware finite-depth negamax and alpha-beta, abstract acyclic-game TT flags, finite graph WDL attractor and finite toy UCT. Iterative deepening, production quiescence, NNUE and a fully history-safe chess TT are discussed but **not** implemented as functioning engines.
- **Source provenance:** fourteen identified research, FIDE-law and software references M01–M14, with full URLs and limitations; no exact-source-page primary-paper examination claimed.
- **Measured benchmark:** GitHub Ubuntu runner reported AMD EPYC 7763, Python 3.12.16, python-chess 1.11.2, 2 warmups and 7 measurements per workload. Starting-position perft: depth 2=400, depth 3=8,902, depth 4=197,281. At start position depth 3 under the same material evaluator, unpruned negamax expanded **9,323** nodes, alpha-beta **581**; corresponding median observed wall-clock times were **271.39 ms** and **17.96 ms** respectively. This is **neither a SOTA nor an engine Elo claim**; shared CI timing is variable and these are small Python workloads. All nine scenario measurements and caveats in [BENCHMARK_RESULTS.json](../editions/volume-06/BENCHMARK_RESULTS.json).
- **Permanent complete source/research archive:** [Volume VI edition files](../editions/volume-06/README.md). Complete ZIP SHA-256 **01d31f848abdbe2dfee5d0cc09fab43d00e604fa4e360269d5d4af6131116f96**, omnibus PDF SHA-256 **d9d0d0f7fc1f3549acdff9615a9620f6279a02561ae798c8ce9e92b0755f1d8b**.
- **Reproduced locally from workflow artifact:** ZIP integrity check passed, **38 internal SHA-256 entries checked**, PDF page count 44 confirmed, sampled cover/contents/chapter/final page rendered and inspected.
- **Outstanding**: independent proof-specialist review, exact scholarly paper page pinpoints, complete formal theorem-prover checking, optimized production engine comparisons, history-safe production TT, independent full chess rules engine implementation, stronger independent benchmark replication, comprehensive print proof and publisher licence approval. **NO claim to have mathematically solved chess or reached global SOTA.** [Open critical release gate #6](https://github.com/SaridakisStamatisChristos/boardgames/issues/6).

**Current status:** technical research draft and executable demonstrators **built, tested and archived**. Fully peer-reviewed final critical edition: **NOT YET**.

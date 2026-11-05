# Book X — Reproducibility, Falsification and the Limits of Chess Algorithms

*The Mathematics and Algorithms of Chess · original technical research draft*

## 1. The algorithm is not its benchmark

An algorithm has a defined contract and mathematical properties. A program is a particular implementation of that algorithm under a programming language and runtime. A benchmark is an empirical measurement on one workload, one machine, and one execution environment. Mixing these categories produces unreliable research.

For example, alpha-beta pruning can be proved to preserve finite-tree minimax under sound bounds. A Python implementation can be tested against an unpruned oracle. A GitHub Actions runner can measure the time taken by each algorithm on several positions. These are three different claims: mathematical soundness, observed program correctness on samples, and observed speed in a specific environment.

A study becomes credible when each conclusion is explicitly matched to the strongest evidence that supports it. A benchmark win cannot repair a correctness bug. An inductive proof that an algorithm is correct cannot guarantee that one implementation is fast. A successful unit test does not imply full functional coverage.

The Chess Codex adopts an evidence ledger precisely to prevent these promotions of confidence across unrelated categories.

## 2. Problem contracts before optimization

To benchmark a search algorithm meaningfully, define the task before testing alternatives. What is the input? A legal FEN alone, or a board with historical move stack? What is the output? A best move, a score, a legal-move count, a WDL classification, or a set of sampled policy values? What is the objective? Exact finite-depth minimax, maximum playing strength under a time control, or minimum latency for evaluating a batch?

The resource model is equally important. Is memory bounded? Can computations cache between queries? Is initialization included? Are openings or tablebase files already loaded? Are all algorithms using the same evaluator and game rules? Without answers, reported speedups can reflect non-equivalent work.

For this textbook's reference benchmarks the tasks are deliberately narrow. The perft baseline counts legal depth-d paths with no draw adjudication. The minimax and alpha-beta baselines evaluate the same legal states under the same material heuristic, terminal convention and depth. Both run in the same Python process with python-chess as the rules library. This creates meaningful semantic equivalence even though it does not reproduce the performance characteristics of a production C++ engine.

## 3. Correctness oracles and differential testing

When the expected result is known, an oracle can reject incorrect implementations. The initial chess position's perft counts offer a direct move-generator oracle for small depths. A simple unpruned negamax supplies a finite-horizon value oracle against which a pruning algorithm can be compared. A retrograde graph solver can be checked against hand-constructed win/loss/draw examples with known results.

Differential tests are especially useful for complicated optimizations: change one mechanism, run both implementations on the same generated inputs, and compare outputs. If the optimized version disagrees with the trusted baseline, preserve the smallest counterexample and inspect it before continuing to optimize.

The provided tests generate multiple legally reachable chess states through seeded move sequences and compare alpha-beta values against negamax across depths and move orders. For abstract game DAGs, the tests create many small layered graphs with transpositions and verify exact equality between a simple oracle and a bounded transposition-table search.

A passing test suite does not establish universal program correctness. It establishes that the implementation survived the tested cases. Its value lies in revealing assumptions and creating regression guards, not replacing a proof.

## 4. Counterexample-guided refinement

An algorithm that is claimed correct should be attacked with the smallest relevant adversarial examples. For game search, examples include a mate at the depth boundary, a move order that delays discovering a cutoff, a narrow-window fail-high result, and two histories with the same board placement but different repetition rights.

For a transposition table, test exact versus lower/upper flags and depths smaller than the stored record. For retrograde WDL, test a cycle with a drawing escape, a forced loss whose every successor is winning for the opponent, and a winning position with exactly one losing successor for the opponent. For Monte Carlo planning, test whether the opponent's move selection reverses the reward orientation.

The counterexample should be recorded in a form another researcher can replay. A UCI move sequence and full FEN establish a chess state. A small JSON edge list and terminal payoffs establish an abstract game. A random seed helps reproduce generated cases, but the individual minimized witness should also be preserved because library versions may change the random-generation process.

This style of research is deliberately adversarial toward one's own preferred algorithm. The purpose is to discover failure before claiming success.

## 5. Mathematical evidence states

One useful classification is to treat each algorithmic claim as proposed, specified, analyzed, surviving attempted refutation, empirically validated, proved, or formally verified. The order is not a universal pipeline; mathematical proof and empirical benchmarking address different propositions. A program can be mathematically justified yet untested in its implementation, or extensively tested yet lacking a proof of global correctness.

For example, the finite-tree negamax recurrence includes a direct induction proof in Book III. Its Python implementation is tested against toy cases and compared with a rule oracle. Neither action produces a machine-checked formal proof. A claim of formal verification would require an actual proof assistant or model checker validating the relevant theorem with no admitted obligations. Such a checker is not included in this edition.

For a published complexity result, like the EXPTIME completeness of a specified n×n chess generalization, the source literature [M05, M13] supports its attribution. This volume does not reproduce the full reduction or certify it independently. The reader should therefore distinguish a published theorem whose proof lies in a cited source from a new proposition proved in the current manuscript.

## 6. Benchmark protocol and uncertainty

A robust benchmarking record names the benchmark and its exact workload; reports runtime/compiler/library versions; records hardware and operating system; specifies seeds, warmups, repetitions, cache state and threading; and preserves machine-readable samples or summaries. It also reports failures rather than dropping slow or incorrect cases from the output.

The benchmark harness supplied with this volume records wall-clock nanosecond measurements after warmups, reports the median and an empirical upper percentile, and writes a JSON record with the host CPU label, Python version, chess library version and GitHub runner commit. It also writes a Markdown summary and SHA-256 checksum for the results.

**Important limitation:** shared CI runners do not guarantee CPU isolation, constant frequency or stable thermal behavior. Seven measurements per workload are enough to show an order-of-magnitude difference in a teaching experiment, not to support a 0.3% micro-optimization claim. Stockfish's benchmark guidance recommends substantially more repetitions for small engine changes and warns that nodes per second vary across versions and networks [M08, M12].

Benchmark data are not extrapolated to the strength of a chess engine, the number of legal positions, or the possibility of solving chess.

## 7. Failures to avoid

**False exactness.** A finite-depth score is exact under its explicit evaluator but not necessarily a true game value. An alpha-beta fail-high is a lower bound unless a full-window re-search establishes exactness.

**False state identity.** A four-field FEN key is useful for an opening graph but incomplete for history-sensitive repetition and draw claims.

**False external validity.** A toy UCT success does not show that an MCTS program plays strong chess. A few depth-three search timings do not predict behavior at depth thirty.

**False proof status.** Passing tests, finding no counterexample or citing an unpublished intuition is not formal verification.

**False novelty.** Recombining known techniques into a new implementation can be useful engineering without constituting a new algorithmic invention. Novelty requires comparison with current prior art and defensible contribution boundaries.

**False publication completeness.** A technically coherent first edition still needs source-page checks, code review, proof auditing, typography inspection, rights review and, for a claim of research-quality benchmarks, independent replication.

## 8. Complexity of generalized chess

One of the most important limitations concerns what it means to "solve chess." Standard 8×8 orthodox chess is a finite, completely specified game under a finite-state interpretation that incorporates draw rules. In principle its value is a mathematically well-defined proposition, but computing that value from the initial position is a far more demanding task than solving small toy trees or tablebase endings.

Fraenkel and Lichtenstein showed that a natural family of generalized n×n chess problems is EXPTIME-complete [M05]. This demonstrates hardness as board size grows under that generalization. It does not imply that the initial 8×8 game is a draw, a white win or a black win. Nor does it establish that the particular source code in this Codex is a full strategic solution.

Shannon's foundational 1950 research and its historical archive [M03, M14] likewise show why chess became a computational research problem. It remains important to distinguish the size of a speculative search tree, the difficulty of a generalized decision problem and the exact outcome of one fixed initial position.

## 9. An accountable engineering release

A publication-ready algorithmic book should have a fixed source revision, a complete build command, exact dependency versions, independent test evidence, visible negative results, downloadable artifacts and checksums. Each proof statement should list assumptions, and each benchmark claim should point to recorded measurements. Reproducing the report must not require trusting an author's confidence.

The Chess Codex series now has four exercise atlases, a historical intellectual-history draft, and this mathematical capstone. Their evidence contracts intentionally differ. They should not be collapsed into a single metric of "40,000 solved chess problems" or "six peer-reviewed volumes." The mathematical edition is valuable only insofar as its examples can be independently checked and its limitations remain explicit.

## 10. Final problems and research agenda

1. Specify a full benchmark contract for comparing two chess search algorithms with different implementations but identical input and output semantics.
2. Construct and minimize a move-history counterexample to a board-only draw-status transposition key.
3. Explain why a 64-bit hash is a useful index but not an injective proof of state equality.
4. Classify the evidence state of negamax's finite-tree proof, the tested Python reference, the toy UCT demonstrator, and generalized-chess complexity research.
5. State the extra independent experiments required before a claim of improved real-world chess strength could be made.
6. Derive a testable research question that connects opening-transposition graphs to history-safe search. State assumptions that would falsify the approach.
7. Design a programme for external scholarly peer review of the book's original mathematical arguments and technical source citations.

**Evidence statement:** the reference implementations, test suite and benchmark harness are inspectable and executed through CI; human-checkable direct proofs are printed where given. No global chess solution, independent contemporary peer review, formal theorem-prover success or state-of-the-art engine claim is asserted.

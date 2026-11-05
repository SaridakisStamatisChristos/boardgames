# Book VI — Evaluation Functions, Calibration and Neural Representations

*The Mathematics and Algorithms of Chess · original technical research draft*

## 1. What does a centipawn mean?

A chess engine often reports a numerical score expressed in centipawns. It is tempting to regard a score of +100 as a measurement of an objective one-pawn advantage, or to interpret +300 as a guaranteed three-pawn win. That is incorrect without specifying the engine's evaluation function, search depth, position, side-to-move viewpoint and possible score normalization.

An elementary hand-crafted evaluator can assign each piece a material coefficient. In the Codex's executable example, a pawn is 100 units, a knight 320, a bishop 330, a rook 500, and a queen 900. The current player's material balance is the sum of values of friendly pieces minus enemy pieces. This is not a theorem that a rook is exactly worth five pawns in every position. A pinned rook, a passed pawn near promotion and a nearly checkmated king illustrate why context changes practical value.

**Counterexample to arithmetic literalism.** Suppose White is up a queen but Black threatens a forced mate in one. A static material evaluator reports White's material advantage; exact terminal search or correctly extended tactical analysis may find the position lost. The material score was not "wrong" relative to its own definition. It was an insufficient proxy for the true decision objective.

## 2. Evaluation as a model under constraints

A heuristic evaluator is a model that maps states into numbers. It can encode material, mobility, pawn structure, king shelter and piece coordination. Different feature representations emphasize different regularities and may generalize differently outside their development data.

The correct model contract specifies what the score is meant to predict: outcome probability under a particular player distribution, expected utility under a policy, a relative ranking among candidate moves, or a handcrafted teaching measure. Without that specification, it is impossible to judge calibration. A score intended to rank moves is not automatically a probability, and a probability trained on one player population may not transfer to another.

The finite-depth search composes the evaluator with adversarial continuation choices. A good evaluator can still produce weak moves if search misses forcing lines; a poor evaluator may temporarily be compensated by deeper search on simple positions. Search and evaluation errors therefore interact, and experiment must separate their contributions.

## 3. Symmetry and sign conventions

For a symmetric zero-sum game representation, one useful invariant is that changing the perspective from the current player to the opponent should reverse the sign of the outcome, when the underlying state transformation is defined consistently. The code uses side-to-move material balance, which respects this convention for the same piece placement with opposite side-to-move.

This does not imply that simply toggling the side-to-move field creates a legal reachable board in every case. Castling rights, en passant and check status may make a fabricated state invalid. Testing evaluation symmetry therefore requires carefully constructed legal states or explicitly abstract values.

A chess engine that confuses a fixed-White score with a side-to-move score can make systematic sign mistakes when applying negamax. This is an unusually easy bug to disguise: the program may still produce legal moves and apparently plausible evaluations in positions with few captures, until a decisive test exposes the inversion.

## 4. Feature interaction and calibration

A linear evaluator has form E(s)=sum_i w_i phi_i(s), where phi_i are features and w_i are coefficients. This form is interpretable in the sense that each feature has a visible weight, but it cannot automatically model every interaction. Two bishops may have different value in an open versus blocked position, a pawn weakness may be compensated by activity, and king exposure may matter much more when queens remain.

Adding nonlinear interactions can improve flexibility but reduces the direct interpretability of individual coefficients. A learned function can capture patterns difficult to hand-code while remaining opaque about which local change caused its preference. Neither representation is intrinsically guaranteed to be accurate.

For empirical calibration, collect positions with a defined outcome label or a trusted reference evaluation, partition data so related game positions do not leak between training and test, and measure both ranking performance and error. If the same game appears in training and test through many nearby positions, apparent accuracy can be inflated by overlap. Test on intentionally different openings, phases and material distributions.

A "confidence score" in chess is not trustworthy merely because an evaluator outputs a precise decimal. Uncertainty needs an empirical meaning supported by validation across the relevant deployment distribution.

## 5. Neural-network evaluation and NNUE

Modern chess software can use neural networks to evaluate positions. Stockfish introduced NNUE evaluation into its principal engine line in 2020, retaining alpha-beta/PVS search rather than discarding traditional game-tree algorithms [M11]. The hybrid design is an instructive refutation of a false dichotomy between "brute force" and "learning."

NNUE's efficient update mechanism exploits changes between nearby board positions during search. A network can be expensive to evaluate from scratch yet relatively efficient to update when only a few pieces move. But the actual speed/quality tradeoff depends on network architecture, compiler, CPU instructions and software revision. Stockfish's own documentation cautions against treating nodes-per-second numbers as directly comparable indicators of strength across different engine versions [M08, M12].

A principled comparison should hold the opponent set and playing conditions fixed, report the network hash and engine revision, and separate positional-evaluation cost from search quality. A slower engine in nodes per second can still select better moves if each evaluated node is more informative.

## 6. Mate scores, bounded scores and scales

Checkmate is not just another large material imbalance. Many engines reserve a special mate-score range to distinguish forced results from ordinary evaluations. If mate distance is represented, the score convention must account for the path length and the viewpoint. Otherwise two transposed paths to the same board can yield inconsistent cached values.

The Codex reference uses an intentionally simple constant for terminal mate outcomes. This proves neither the shortest-mate property nor the strongest move in every game. It gives a clear unit test: a checkmated player to move must receive a large negative score regardless of remaining material.

Different engines may normalize displayed scores differently. Converting their output to probabilities requires an explicit calibration mapping, not a universal fixed conversion. A publication should report raw search metadata and the exact interpretation used before making quantitative claims.

## 7. Mistaking correlation for explanation

A learned model might associate a rook on an open file with favorable outcomes. That statistical relation is not a causal proof that placing a rook on an open file is correct in every position. The defender may have a stronger tactical operation; the rook may be trapped on its file; the apparent advantage may have arisen from a different imbalance.

The distinction mirrors Volume IV's strategy textbook: a measured geometric feature can support a strategic hypothesis, but that hypothesis requires its own analysis and counterexamples. Neural scores can inspire explanation; they cannot by themselves establish historical intellectual priority or chess-theoretic necessity.

## Exercises

1. Evaluate the same material count from both players' perspectives. State exactly when a sign change should hold.
2. Construct a position in which material advantage and immediate terminal outcome disagree.
3. Define an empirical calibration experiment that avoids train/test leakage between related positions.
4. Explain how alpha-beta and NNUE can coexist within one engine. [M11]
5. Explain why comparing nodes per second across engine revisions is not enough to compare playing strength. [M08, M12]
6. Identify which parts of a model's accuracy claim are empirical and which parts might be proven as mathematical properties of its representation.

**Evidence:** code contains only simple material evaluation plus terminal outcomes, not a trained NNUE model or published prediction calibration. The primary developer sources [M08, M11, M12] support the relevant implementation history and benchmarking caution.

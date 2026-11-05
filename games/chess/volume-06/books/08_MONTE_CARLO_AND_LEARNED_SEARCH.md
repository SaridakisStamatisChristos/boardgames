# Book VIII — Monte Carlo Planning and Learned Search

*The Mathematics and Algorithms of Chess · original technical research draft*

## 1. When exhaustive search is not the only approach

Minimax and alpha-beta reason about possible adversarial continuations. Monte Carlo methods instead use sampled trajectories to estimate the consequences of choices, allocating computation where it seems most informative. Sampling can be especially appealing when a game or planning problem has very large branching and when exact evaluation at every successor is prohibitively expensive.

A sample-based method must be understood statistically. It does not ordinarily certify the true best move with a finite number of rollouts. An estimate may be biased by rollout policy, exploration schedule, unequal sampling of branches or mistaken assumptions about the reward process. A strong technical textbook must distinguish convergence results under stated assumptions from empirical playing strength in a real chess engine.

The classical **UCT** algorithm was introduced by Kocsis and Szepesvári in 2006, applying upper-confidence ideas to tree planning. The published work analyzes conditional consistency and finite-sample properties in particular finite-horizon or discounted Markov decision-process settings [M09]. These results cannot simply be transferred as a theorem about arbitrary full chess under adversarial rules, finite hardware and a neural evaluator.

## 2. A bandit at each decision node

A multi-armed bandit models repeated choices among alternatives with uncertain reward distributions. A common upper-confidence expression is:

U(a) = Q(a) + c sqrt(ln N / n(a)).

Here Q(a) is the observed mean reward for action a, N is a suitable parent visit count, n(a) is the number of times the action was tried, and c controls exploration. The second term is large for rarely sampled actions, encouraging exploration, and shrinks as evidence accumulates. The formula is a selection heuristic whose theoretical properties depend on the chosen problem model.

At an adversarial node, the sign of exploitation must reflect whose turn it is. If rewards are stored from the root player's perspective, the opponent should prefer actions with *lower* root reward. Adding a positive exploration bonus is still appropriate, because the opponent also needs to investigate uncertain choices. An implementation that maximizes root reward at both players' turns models a cooperative game rather than a zero-sum opponent.

The included UCT demonstrator stores payoffs from the root perspective and multiplies the exploitation term by +1 on root-player levels and -1 on opponent-player levels. The test suite confirms that a fixed-seed toy problem concentrates visits on the genuinely winning root choice. It does not claim that a few hundred simulated samples guarantee a correct chess move.

## 3. Selection, expansion, simulation and backup

A basic Monte Carlo tree search repeats four conceptual operations. First it selects a path using current tree statistics. Next it expands an unvisited successor. It then runs a simulation or obtains a value estimate for the reached state. Finally it backs the observation up along the visited path, updating visit counts and cumulative returns.

These phases should not be conflated. The policy used to sample outcomes can differ from the policy used to choose which branch to explore, and both can differ from the final policy used to play a move. A rollout distribution can be systematically misleading if it plays unrealistic replies: a sharp sacrifice might win against random defense but fail against accurate calculation.

The Codex example uses deterministic seeded randomization for its expansion choices and terminal outcomes in a finite toy tree. It reports root child counts and sample mean rewards, which can be reproduced under the same seed. It does not include a neural network, policy training, batched GPU inference or sophisticated chess legality.

## 4. Sampling under a zero-sum payoff convention

Suppose the root chooses between A and B. Move A leads directly to a terminal state that is a loss for the next player; B leads directly to a win for the next player. The correct root utilities are +1 for A and -1 for B. In a model with finite rollouts, the sample means should converge toward those values and the winning move should accumulate more visits under a sensible exploration policy.

This example is deliberately easy. It verifies reward sign handling and selection logic but does not demonstrate competence on long tactical chess trees. More difficult problems require the sampling procedure to find rare defensive replies, handle long delayed rewards, and avoid overconfidence about moves never sufficiently investigated.

A surprising statistical failure can occur when an attractive line has high average rollout return only because the opponent was sampled weakly. Against a strong adversarial opponent its value may be far lower. This is one reason sample policies and value networks must be evaluated on adversarial test sets, not only by average success against a casual rollout policy.

## 5. UCT versus PUCT

A learned policy can provide prior probabilities for which actions appear promising. Variants often called **PUCT** combine those priors with visit counts and a confidence bonus, guiding search toward actions a model expects to be useful while retaining exploration. Their exact formula and constants vary across implementations and publications, so a reader should not infer a universal algorithm from the acronym.

The central design choice is how to balance a model's prior belief against new evidence from tree search. A biased prior can focus computation productively when it is accurate; it can also delay discovery of an important move that the model underrates. Search therefore interacts with evaluation uncertainty in a way quite different from simply sorting moves once by a static heuristic.

AlphaZero's 2018 paper describes a system that learned from self-play and combined a deep network with tree search across chess, shogi and Go [M10]. The research establishes a major engineering milestone under its published conditions. It does not imply that modern chess search is exclusively Monte Carlo: Stockfish's NNUE development illustrates a successful neural evaluator integrated into alpha-beta search [M11].

## 6. Selection bias, uncertainty and stopping

Once a stochastic algorithm selects actions based on observed rewards, the data it collects become adaptively biased toward the currently attractive options. A naïve confidence interval that assumes fixed independent sampling may no longer have its advertised coverage. Theoretical analysis of adaptive bandit algorithms addresses these conditions through appropriately designed bounds; a textbook should not recycle a standard independent-sample formula without checking the assumptions.

Stopping matters. A method that performs 100 rollouts has much weaker evidence than the same method with millions, but more simulations do not automatically repair a mis-specified game model or reward orientation. The result also depends on the fraction of compute spent exploring defensive replies. The most effective verification compares sample-based recommendations with exact minimax on small fully enumerable toy games, then tests harder cases against stronger independent reference searches.

No stochastic experiment, regardless of its sample size, becomes a mathematical proof unless the domain of uncertainty and proof method are explicitly satisfied. A numeric score with six decimal places can still be an uncertain estimate.

## 7. Hybrid algorithms and the false dichotomy

The modern field should not be narrated as "classical calculation replaced by neural intuition." Tree search and learned evaluation are different computational components. One may use alpha-beta with a neural evaluator; another may use MCTS with a learned prior; another may use handcrafted or tabular values at the end of a search. Each design reflects tradeoffs among computation, data, explainability, hardware and robustness.

The important educational question is which components have independently validated behavior and which rely on empirical generalization. The rule engine should always produce legal moves. The search should respect the specified perspective and reward. The value estimator should be assessed out of sample. The final move-selection mechanism should be tested in conditions matching its intended use.

## 8. Experimental exercises

1. Derive the exploration bonus and explain why it decreases as n(a) increases.
2. Construct a two-step zero-sum toy game where an implementation that maximizes root reward at every level chooses an incorrect move.
3. Hold the seed fixed and compare UCT root statistics for 10, 100 and 1,000 rollouts. Report the actual observations, not an assumed trend.
4. Design a rollout policy that overestimates a dubious sacrifice because the opponent fails to find the only defense.
5. Explain how a learned prior can help and also harm early search allocation.
6. Distinguish UCT's published conditional consistency result from a claim that any modern chess engine will be optimal after finite simulations.

**Evidence:** [M09] supplies original UCT literature and [M10–M11] supply contrasting learning/search architectures. The executable module demonstrates only finite toy-tree UCT with seeded rollouts and explicit sign handling, not a chess-strength benchmark or a formal convergence checker.

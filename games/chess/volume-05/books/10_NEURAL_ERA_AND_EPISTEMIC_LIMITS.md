# Book X — Neural Chess and the Changing Standard of Evidence
## AlphaZero, learned evaluation, Stockfish NNUE, and what remains human

*Chess Codex V — original historical research draft.*

### 1. From designed evaluation to learned evaluation

Traditional chess engines typically combine move generation, adversarial search and numerical evaluation. Historically, much of the evaluation was specified by programmers and informed by human chess expertise, though search and tuning could reveal unexpected best moves. The late 2010s introduced more visible examples of systems whose positional evaluation was learned through data and self-play.

The distinction is easy to blur. A model trained from examples is not a system that knows no rules; chess legality and the game environment still structure the problem. A model that learns to evaluate positions does not necessarily perform an exhaustive search. A hybrid chess program may use a neural evaluator inside a conventional alpha-beta search rather than replacing all earlier algorithms.

A rigorous account must therefore separate three things: the **rules of the environment**, the **mechanism by which the model learns positional preferences**, and the **algorithm that chooses among legal moves at decision time**. These are independent design choices even when a single program combines them.

### 2. AlphaZero and self-play reinforcement learning

Google DeepMind's published account of **AlphaZero** describes a learning system that began with the game rules and improved by playing itself. The research group published its expanded public explanation on **6 December 2018**, following earlier results discussed in 2017 [H21]. It describes a neural network used with **Monte Carlo Tree Search** to guide move choice in chess, shogi and Go.

The intellectual importance is not that a computer discovered that knights can fork or that kings must be safe. Those are enduring features of the legal game. It is that a program could develop strategically useful preferences through self-play rather than relying entirely on a list of handcrafted chess heuristics supplied by authors. Its evaluations could lead human analysts to reconsider familiar tradeoffs between material, activity and king safety.

But claims that the system "rediscovered every chess principle" or "proved new theory" would be too strong. A program's preferences can depend on its training, search and match conditions. Learning a strong policy is an empirical outcome; proving a move best in the mathematical sense is a much more demanding statement.

### 3. Reading a machine victory as evidence

DeepMind's report details match comparisons against versions of Stockfish and discusses very different computational profiles [H21]. Such results establish the performance of named programs under a specified experimental setup. They should not be detached from the choice of chess version, opening protocol, time control, hardware or software configuration.

An engine can be compared with another by direct games, by held-out positions, by tactical test suites, by opening diversity or by endgame accuracy. No single test measures every dimension. A network may offer striking positional moves while still requiring specific defensive calculation; a conventional alpha-beta engine may produce superior tactics in some contexts. Readers should therefore resist an oversimplified replacement narrative.

A good historical claim is: the AlphaZero research demonstrated highly competitive self-play learning under its published conditions and influenced discussion of chess evaluation. A bad historical claim would be: all earlier methods became obsolete in 2018, or every unexpected AlphaZero sacrifice is objectively correct against any legal defense.

### 4. Stockfish adopts NNUE in 2020

One of the clearest examples of methodological convergence is Stockfish's integration of **NNUE** evaluation. The Stockfish developers announced that NNUE landed in the codebase on **6 August 2020** and described the change in a post dated **7 August** [H22]. The announcement explains that efficiently updatable neural evaluation works within the engine's alpha-beta/PVS search.

This is historically important because it does not simply replace classical calculation with a mysterious neural intuition. It demonstrates the possibility of combining a learned evaluator with a carefully optimized conventional search architecture. The search still evaluates alternatives under legal constraints; the neural component changes how positions are scored and may influence which branches are prioritized or retained.

It is misleading to tell students that modern engines "only learn" or "only brute-force search." Their architectures can integrate learned representations, handcrafted structural constraints, highly tuned search methods and accumulated testing infrastructure. The history is one of hybridization.

### 5. MuZero and what is meant by knowing the rules

DeepMind's **2020** MuZero account describes systems that learn a model useful for planning without being supplied the environment's full rule description in advance, across chess and other domains [H23]. The distinction from AlphaZero matters: "knows the rules" can mean having a hard-coded legal move generator, a learned transition model or access to a simulator while learning. These are not equivalent statements.

The philosophical attraction of MuZero is that planning can be mediated by a learned model of consequences rather than by complete external knowledge of the game's dynamics. But it would be careless to infer that a successful chess application demonstrates general intelligence in every possible domain. Chess is a structured, fully observable and adversarial game; many real-world decisions involve missing information, poorly defined utilities and changing participants.

To study the development rigorously, compare the experimental protocols and model assumptions of the papers. Do not let the rhetorical phrase "without rules" erase the system's need for an environment in which actions and outcomes can actually be experienced.

### 6. Why machine explanations are not human reasons

A chess engine might prefer a rook lift that seems inexplicable to a strong player. Replaying the engine's principal variation can reveal that the rook move restricts the opponent's king or prepares a pawn break several moves later. But the displayed line is not identical to a causal explanation. It is evidence from which an analyst may develop a causal account.

One of the most interesting changes in chess thought is that the direction of teaching can reverse. Instead of encoding a known human principle in a machine evaluator, humans may derive new hypotheses from machine-selected continuations. The hypothesis must then survive deeper search, alternative lines and practical tests. A move that works once does not instantly become a general law.

This preserves a demanding role for the human scholar. The machine can examine alternatives on a scale no individual can match, but explaining *why* an idea is transferable between positions requires selecting meaningful relations among pieces, pawns, tempo and defensive resources. The scholar also traces the historical development of those explanations, which a node score cannot independently establish.

### 7. Training data, hardware and reproducibility

Neural-engine comparisons are particularly vulnerable to omissions about data, compute and software identity. Hardware differences can influence search throughput; training data can contain unintended selection biases; different engine versions may incorporate nontrivial architectural changes. A published benchmark without its conditions is not an absolute measure of intelligence.

In a serious research archive, record the software revision, evaluation network hash, hardware, threads, time controls, position set, training split, opening suite, tablebase access and statistical method. When some fields are missing, report the uncertainty rather than inventing them. Comparison of neural networks and alpha-beta engines should be made under explicit, fair and reproducible conditions as far as possible.

The same principle applies to historical publications. The exact edition of a Philidor or Nimzowitsch text is analogous to the exact commit of an engine: the description "same work" can conceal important changes in the material being examined. Critical bibliography and software versioning are different techniques serving the same epistemic goal—reconstructable claims.

### 8. Does neural chess end the history of chess thought?

It may be tempting to announce that modern engines have reached the final solution to strategic theory. That conclusion is not warranted. Strong play does not equal proof of solved chess, and a reproducible numerical advantage does not automatically provide an intelligible general principle. New programs, new training regimes and new ways of interpreting the game continue to emerge.

More importantly, human chess thought has never been solely about playing the objectively strongest move. It includes how knowledge is taught, transmitted, represented and challenged. A novice's conceptual understanding, a historian's attribution of an idea, a coach's explanation of a defensive plan and a machine's high-dimensional evaluation answer different questions.

The ten-book history therefore ends not with the replacement of human chess by an artificial master, but with a more interesting intellectual arrangement. Human and machine reasoning now coexist in an increasingly recursive cycle: theory generates algorithms; algorithms generate counterexamples; counterexamples reshape theory; and historical scholarship helps keep the record of that process honest.

### Seminar exercises

1. Separate AlphaZero's known chess rules, self-play training process and move-selection method. [H21]
2. Explain why NNUE in Stockfish is not proof that conventional alpha-beta search has disappeared. [H22]
3. Identify what "without rules" means in DeepMind's MuZero account and distinguish it from the claim of no environmental interaction. [H23]
4. Design a fair engine tournament protocol that records software, networks, hardware and time controls without treating a single result as universal.
5. Propose an example where a machine principal variation could support—but not itself constitute—a human causal explanation.

### Source and verification note

**H21–H23** are first-party technology accounts. Their dates and described mechanisms have been checked against those authors' public reports. The full original Science/Nature articles, supplementary training data, external independent benchmark replications and software version comparisons are NOT represented as fully reverified here. Performance claims remain attributed, configuration-bounded assertions rather than mathematical generalities.

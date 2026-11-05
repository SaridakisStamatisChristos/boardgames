# Volume I — The Encyclopedia of Chess Tactics
## Part One: Seeing, Calculating, and Proving

*Original editorial manuscript, working critical edition, 5 November 2026.*

> A move is not strong because it belongs to a named pattern. A pattern is useful because it helps us discover, test, and explain a strong move.

### Preface: what this encyclopedia is for

Chess tactics are often taught as an assortment of images: a knight fork, a bishop pin, a rook on the seventh rank, a queen sacrifice, a king caught behind its own pawns. Images are indispensable, but they are not explanations. A fork may lose a piece; a pin may be entirely harmless; a mating threat may be illusory. The purpose of this work is to connect the reader's recognition of configurations with a disciplined account of **why a concrete continuation survives the defender's best resistance**.

The work therefore has three simultaneous purposes. It is a visual library of tactical patterns, a graded exercise course in calculation, and a reproducible archive of positions and variations. In the exercise book, the reader sees a legal position and a side to move, without advance disclosure of the key tactical motif. In the answer book, every move can be reconstructed from the printed FEN and machine-readable UCI/PGN. The textual solution distinguishes what the moves demonstrate from what an engine has evaluated and from what a human editor has independently established.

This distinction is not pedantry. If one is shown a beautiful move and merely watches a cooperative opponent lose, one has learned a miniature story, not an instrument of analysis. Tactical competence requires repeated encounters with resistance. The question is not simply "What can I threaten?" but "If I play this, what is my opponent *allowed* to do, and which of those replies makes my idea least attractive?"

### Chapter 1. The grammar of forcing play

At each turn, a player chooses one legal move from a finite set. A line of play is an ordered sequence of alternating legal moves. An instructive combination is usually narrower than the game's whole variation tree: certain moves create urgent threats or binding constraints, reducing the plausible responses without necessarily reducing the number of legal moves.

Three families of moves deserve first inspection: checks, captures, and threats. The familiar order is a **search heuristic**, not a theorem saying every winning combination begins with a check. A quiet move may threaten a mate or set up a geometry that the opponent cannot neutralize. Conversely, a check may gain a tempo for the defender, allow the checking piece to be captured, or eliminate a more ambitious continuation. The analyst must ask which features of the position actually compel a reply.

It is useful to separate four claims that are often conflated:

1. **Legal:** every move can be made under the rules of chess.
2. **Tactically characteristic:** the line illustrates a recognizable mechanism, such as attraction or a discovered attack.
3. **Sound under best defense:** no relevant defense refutes the intended objective.
4. **Optimal:** the first move is among the best moves under a stated evaluation criterion.

An exercise can satisfy the first claim yet fail the other three. A finite-depth engine can supply powerful evidence for the third and fourth without converting those claims into mathematical proofs. In this encyclopedia, no datum is allowed to silently inherit a stronger status than the evidence warrants.

The central working distinction is between **candidate generation** and **candidate refutation**. Motif recognition suggests candidates. Calculation tries to break them. A compelling solution records the mechanism and the defense that made this calculation necessary.

### Chapter 2. Double attacks and forks

A double attack creates two or more consequential threats, but their simultaneous existence alone does not guarantee an advantage. If the opponent can parry both by one move, force a perpetual check, interpose with tempo, or seize a larger prize, the apparent fork may be a false positive. The fork is a geometric instance of the double attack: one unit attacks multiple targets from a single square or through a single move.

Knights provide memorable examples because their attacks leap over intervening men and often combine attacks on king, queen, and rooks. Pawn forks deserve equal attention. A pawn advance may attack two pieces while restricting retreat squares and exposing an open line; its low material value can make ordinary capture-based solutions unavailable. Kings can fork material in simplified endings, where king activity and proximity are decisive.

The reader's diagnostic sequence should be explicit. First locate *targets that cannot be ignored*: a checked king, an undefended queen, a loose rook, a vulnerable mating point. Second identify potential attacking squares. Third count not just attacked targets but **safe landing squares** and **escape moves**. Fourth search for forcing counterplay. Finally evaluate the resulting position, accounting for any exchanges required to execute the threat.

When two threats exist, do not decide prematurely that both are independent. A defense may create a discovered check and evade both. One target may be poisoned because taking it permits a mating attack. The tactical purpose of a fork exercise is precisely to teach the reader to discriminate between visual geometry and realizable profit.

### Chapter 3. Pins and skewers: asymmetric mobility

A pin constrains a piece because moving it would expose a valuable unit or a more serious threat. In an **absolute pin**, the pinned piece cannot legally move in a way that exposes its king to check. In a **relative pin**, the move is legal but may expose a queen, rook, or critical square. This legal distinction must not be blurred: a relatively pinned defender sometimes should move anyway, accepting material loss to obtain decisive activity.

The immediate positional question is not merely "Which piece is pinned?" It is "What can be accomplished because that piece is constrained?" A pinned knight may no longer protect a central pawn. A pinned pawn may be unable to capture an attacking bishop. A pin on an important file may allow a pawn advance whose defense formerly rested on the immobile unit.

A skewer reverses the usual ordering of a pin: a more valuable or vulnerable unit is attacked first, and a second target lies behind it. The front unit must move or permit a greater loss; the rear unit may then fall. The name identifies the visual relationship, while the calculation determines whether the secondary capture can actually be made.

Before executing a pin or skewer, check the status of the attacking piece. Is its line obstructed? Can it be exchanged? Does the opponent have a check that frees the constrained piece with tempo? Can an interposition create a counterattack? The same diagram can contain both a genuine constraint and an overlooked resource that renders the whole tactic irrelevant.

### Chapter 4. Discovered attack and double check

A discovered attack appears when a move uncovers an attack by another unit along a line. It combines the action of the moving piece with the newly liberated line of a rook, bishop, or queen. The moving unit may simultaneously attack a separate target, creating a double threat that is difficult to answer in one move.

The strongest discovered attacks are not necessarily checks. Uncovering an attack on a queen while delivering a counter-threat elsewhere can be just as decisive. What matters is the defender's limited capacity to address both actions.

A **double check** is special because both the moved piece and the exposed line give check simultaneously. Ordinary interposition or capture of just one checking unit does not suffice: the king must escape to a legal square, unless the position was misread. Thus double checks can simplify analysis, but a claim of forced mate still requires examination of the king's possible flights and the subsequent replies.

In problems of this family, the disciplined question is: Which unit must vacate which line, and what useful task can that unit perform while vacating it? A quiet retreat may be stronger than an immediate capture if it opens the line and maintains a second threat.

### Chapter 5. Deflection, decoy, and removal of the defender

Tactical prose frequently treats deflection and decoy as synonyms. They are related but not identical explanatory mechanisms. **Deflection** removes a defender from a duty, often by forcing or enticing it to leave a critical square, line, or protected object. **Decoy** draws an opposing unit *onto* a square where a second action becomes possible. In both cases, the causal object is the defender's dependence on position.

A defender may protect a mating square, a rook, a promotion path, or a king's flight square. The analyst should write down the precise obligation before calculating: "This bishop is the only guardian of..." or "The queen cannot simultaneously protect..." Without that sentence, a sacrifice that appears attractive may have no tactical foundation.

Removal of the defender can be accomplished by capture, exchange, a pin, an overload, or a forcing threat. Capturing the defender directly is only one method. Sometimes the material given up is the essential price of destroying the support structure; sometimes an apparently cheaper move fails because the defense has time to recover.

Each such exercise has two levels of solution: the visible sacrifice or forcing move, and the less visible **dependency** that makes the follow-up work. The dependency deserves pride of place in the written explanation.

### Chapter 6. Overloading, interference, and clearance

Overloading occurs when one defender has incompatible obligations. A queen may guard mate on one square and protect a rook elsewhere; a rook may have to maintain a back-rank defense and stop a passed pawn. The key tactic does not create these duties from nothing; it exploits their incompatibility.

Interference attacks a *line of communication*. Inserting a piece between a defender and the object it protects, often with tempo, may turn an otherwise sound defense into an impossibility. Clearance is the complementary operation: one of our own units departs from a line or square so that another unit may use it. Because both families concern occupancy and access, they are best studied together.

These motifs are not confined to material combinations. An interference move may destroy a coordination pattern around the king. A clearance sacrifice may open the route for a passed pawn or free a square for a decisive knight jump. In each case identify the relevant geometry: a file, a rank, a diagonal, or a square whose accessibility has changed.

The instructive error is to confuse the *name* of the move with its *effect*. "A clearance sacrifice" is not a proof that the move is good. Identify what is cleared, what uses the released space, and why the opponent cannot exploit the time spent.

### Chapter 7. Intermediate moves and quiet resources

The intermediate move, or *zwischenzug*, interrupts the expected sequence. Where an observer anticipates recapture, a check, threat, or counterattack changes the order of operations. Its power is temporal: a move that would be answered immediately in one order may become effective when inserted before the recapture.

A useful exercise is to examine every seemingly forced exchange and ask, "Must I recapture now?" The answer often depends on whether an overlooked checking move changes the defender's ability to keep the material.

Quiet tactical moves are harder to detect because they lack an immediate check or capture. They may restrain an escape square, attack a point twice, clear a route, or place a defender in zugzwang-like difficulty. A reader searching only checks and captures will miss them. The correct extension of the forcing-move heuristic is not to abandon it but to add **concrete threats** and **preventive constraints**.

Quiet-move problems should be solved without retrospective mysticism. Once a quiet key is revealed, test every forcing answer to the newly established threat. If the quiet move only works against an implausibly passive reply, the problem is not yet adequately explained.

### Chapter 8. Mating nets and the psychology of king safety

Mating combinations exploit a uniquely asymmetric objective: a king cannot be sacrificed, and any legal check must be met. This makes mating threats capable of outweighing substantial material imbalances. Yet the presence of checks does not by itself imply a mating net.

A net restricts the king's mobility, often through cooperation among heavy pieces, minor pieces and pawns. A rook on an open file may supply access; a knight may cover the critical escape squares; a pawn may prevent an otherwise available flight. The decisive element is frequently the *last uncovered square*, not the most spectacular checking move.

The solver should list legal king moves, possible captures of the checking unit, interpositions, counterchecks, and perpetual-check resources. This is especially important in positions with open kings where each side may threaten mate. A beautiful attack is unsound if the attacker overlooked the defender's forcing check.

When a problem advertises a mate in a particular number of moves, its status is stronger than a general claim of advantage. The full mate-distance assertion requires an appropriate verification procedure. Short tactical sequences from game databases may be excellent teaching material without constituting a certified unique-mate composition.

### Chapter 9. Pawns, promotions and the transformation of value

Pawn tactics force the reader to confront a temporal valuation problem. A pawn is generally a low-value material unit, yet its ability to promote can make a single tempo more important than a rook. The decisive issue may be whether a passed pawn can cross the next square, whether the king falls within its square of promotion, or whether the opponent can force a perpetual check.

Underpromotion should not be treated as mere eccentricity. Promoting to a rook, bishop, or knight is warranted in specific tactical circumstances, including avoidance of stalemate, immediate checks and forks, or a specialized mating pattern. A correct answer must specify **why ordinary queen promotion fails or is inferior**, not merely celebrate the rarity.

Pawn breakthroughs may be combinational even without immediate capture. Two connected passers can impose mutually incompatible defensive duties. A distant passed pawn may act as a decoy, attracting the king away from another area. These patterns place tactics in direct dialogue with endgame theory, to be developed in Volume II.

### Chapter 10. Sacrifices, compensation, and calculation

A sacrifice is a transaction whose compensation is delayed, indirect, or nonmaterial. Material offered for a forced mate is easy to rationalize after the fact; a genuine calculation asks why the defender cannot decline, return, or neutralize that material. Thus the right question is not "How much did the player sacrifice?" but "Which continuation made the transaction favorable?"

Different sacrifices buy different things: opened lines, exposed king squares, tempi, piece activity, structural damage, or a passed pawn. A sound annotation must enumerate the assets acquired and identify the variations that preserve them against serious defense.

Avoid using an engine evaluation as a substitute for this causal account. A score of +2.0 may indicate a winning advantage under the engine's assessment, but it does not by itself say whether the position is winning because of king safety, material, fortress prevention, or a later endgame. Numerical evidence and explanatory prose answer distinct questions.

For long combinations, the technique is to identify **stable points**: after a forcing sequence, where can the position be evaluated without relying on a further unsupported tactical promise? These may be a recovered material balance, a forced mate, a dominant passed pawn, or a simplified ending with a clear plan.

### Chapter 11. Defensive tactics and the strongest reply

An encyclopedia of tactics that only teaches attacks trains one-sided calculation. Defensive themes require the same imagination: countercheck, zwischenzug, perpetual attack, liquidation, sacrificial obstruction, repetition, and opening an escape square at exactly the right moment.

The defender may be worse by ordinary positional criteria yet possess a concrete tactical resource. The attacker may be materially ahead yet lose to a skewer. A defensive combination is therefore not necessarily the mirror image of an attack; it may change the objective from winning to drawing, or from holding material to surviving by simplification.

For each solution, identify the opponent's **most inconvenient reply**. In an engine-assisted edition, compare the supplied reply to the engine's suggested defense and disclose disagreement. A line with only one defender reply printed is an example, not a proof that other replies are harmless. Exposing that limitation improves the reader's understanding instead of diminishing the book's value.

### Chapter 12. Calculation as an explicit algorithm

A practical calculation protocol can be written without pretending that a human searches exhaustively.

**Orient.** Locate kings, loose pieces, threats against both sides, advanced pawns, and tactical alignments. Notice whose turn it is. A position may change meaning completely when the move belongs to the opponent.

**Generate.** List checks and captures, then forcing threats, intermezzi, and serious quiet moves. Record candidates before committing to one. Recognizing a motif narrows the search but does not decide the answer.

**Refute.** For each candidate, choose the defender's strongest plausible response. This is the adversarial step. If a candidate survives only a passive reply, do not trust it.

**Extend.** Continue until the tactical situation has stabilized enough for evaluation. Never end calculation on "and White has an attack" when the attack may be met by an immediate resource.

**Evaluate.** Distinguish decisive material, forced mate, positional advantage, and uncertain compensation. If a move depends on an ending, make the ending's claim explicit rather than hiding it beneath an evaluation symbol.

**Compare.** Return to alternative candidates. A sound tactic may be inferior to a simpler tactic, and an elegant move may be an unnecessary risk.

**Record.** Give the final move in SAN and UCI, describe the critical defender branch, and state which claims have been verified by law, computation, or editing.

This algorithm is not meant to mechanize imagination away. It makes imagination accountable to resistance.

### Chapter 13. Pattern learning without pattern worship

The educational utility of 10,000 exercises depends less on the raw number than on selection, spacing, feedback, and transfer. Repeating a motif immediately after its title can measure recognition but not independent discovery. The print exercise books therefore conceal motif labels in the problem statement. The answer books expose the original database labels but explicitly classify them as hypotheses awaiting review.

The three difficulty bands are pragmatic, not psychometric guarantees. Lichess ratings are properties of an online training population and may vary with time and selection. They should not be represented as universal human skill thresholds. A serious edition should eventually report actual item statistics and error patterns, not merely sorting by one rating number.

Repetition becomes educational when it changes the reader's question. The first fork may teach geometry; the tenth should test whether the apparent targets can escape; a later combination should make a fork merely one step in a longer strategic conversion. A correct move played for the wrong reason is useful diagnostic evidence, not the endpoint of instruction.

### Chapter 14. What computational verification can and cannot say

The Codex distinguishes machine-checkable **legality** from chess **soundness**. A valid FEN specifies a position, the active player, castling rights and possible en-passant state. A legal move sequence can be reconstructed deterministically; the position key need not depend on prose or diagram design. That is a strong, falsifiable foundational guarantee.

Engine review is also essential but conceptually different. A modern chess engine searches and evaluates positions under finite resource limits. A depth-12 best move provides evidence at depth 12 with the specified software, threads, hash, time and evaluation configuration. It does not prove uniqueness across unlimited search. MultiPV comparison can reveal alternative candidate moves, and disagreement between the source key and the engine should be flagged, not silently resolved by editing the record to make it look cleaner.

Human review remains necessary for a different reason: engines do not automatically write the best pedagogical explanation or guarantee that an item belongs in a chosen chapter. Motifs overlap. A puzzle tagged "fork" might be primarily won by a deflection enabling the fork. The editor's job is to identify the causal mechanism, the most important defense, the level of assumed knowledge, and whether an answer is genuinely unambiguous to the intended audience.

The archive accordingly exposes separate states: *legal-replay verified*, *engine checked*, *editorially verified*, and *print proofed*. A release can be transparent and valuable before the last of these gates closes, but it cannot borrow the label of a gate it has not passed.

### Closing instruction to the reader

For every position, write down the best defense **before** reading the key. If your move agrees with the answer but your predicted defense does not, the exercise is not finished. If your defense is stronger than the printed line, record it: it may reveal an important alternative, an engine horizon issue, an editorial oversight, or a genuinely superior solution.

The study of chess tactics is not simply practice in seeing moves. It is practice in making reasoning withstand an opponent who is allowed to disagree.

---

## Terminology and evidence guide

**FEN** — complete reconstructable board state, including side to move and game-state flags.

**UCI** — coordinate representation of individual moves; decisive for lossless machine replay.

**SAN** — human-readable notation derived from the legal position, not independently typed for authority.

**PGN** — portable game notation; each puzzle uses SetUp and FEN tags because it starts from a noninitial position.

**Engine top move** — result of a specified finite search, not an unlimited optimality proof.

**Source tag** — classification supplied by the originating dataset; a suggestion for analysis.

**Critical defense** — opponent's most resistant relevant reply, to be justified by calculation and optionally engine evidence.

**Edition status** — separately auditable counts for legality, engine agreement, editorial review and layout proof.

## Source note

The original exercise selections are designed to be reproducible from Lichess's CC0 puzzle export, independently of commercial puzzle anthologies. The contextual chess bibliography is in Volume I's SOURCES_AND_RIGHTS.md. No pinpoint historical attribution is asserted here where an edition-specific source has not been independently examined.
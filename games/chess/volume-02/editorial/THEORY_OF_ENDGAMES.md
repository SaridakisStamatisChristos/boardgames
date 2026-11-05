# The Encyclopedia of Chess Endgames
## The Art of Conversion, Resistance, and Exact Knowledge

**Chess Codex, Volume II — Original theoretical manuscript, working critical edition**

### Preface: endgames are not small middlegames

As armies disappear from the chessboard, the game's demands do not merely diminish in scale. The disappearance of material transforms the value of time, space, proximity, and information. A king that sheltered behind pawns in the middlegame now becomes an essential worker. A single passed pawn may acquire the strategic value of an entire set of minor pieces. A move that looked harmless while fifteen units could create threats may become decisive when the opponent has only two legal moves. Most importantly, positions that appear intuitively similar may differ by a tempo or a square and thereby have opposite theoretical outcomes.

An encyclopedia of endgames should therefore teach three things at once: *theory*, meaning what is won, lost or drawn under correct play; *technique*, meaning how a human can realize the desired result without demanding omniscience at every move; and *resistance*, meaning how the defender can make the stronger side's task more difficult. None of these is interchangeable with the others. A tablebase can certify a position as won while offering little explanation that a person will remember. A positional maxim can explain a common winning method but fail in a concrete exception. A difficult draw may be theoretically straightforward yet practically nearly impossible to defend without precise knowledge.

In this volume, the reader meets endgames both through independently composed prose and through a reproducible atlas of chess positions. The first chapters organize the recurring mechanisms. The exercise books present configurations without prompting the answer. The answer books give a legal move, independent tablebase evidence where available, and an explicit report of alternative moves preserving the same win–draw–loss result. A calculation problem is not magically solved because a machine has returned a move. The task is to learn the cause of the move's effectiveness, the relevant defensive choice, and the limits of one's confidence.

### Chapter 1 — The active king

The king's ability to move one square in any direction becomes a source of positional strength when the opponent's mating threats have subsided. A central king can control entry squares, support a passed pawn, oppose another king and attack vulnerable units. This does not mean "always centralize." A king may have to remain in the pawn's square, protect a fortress boundary or avoid an enemy checking net. The correct principle is to improve the king's *useful influence* relative to the actual threats.

King activity is difficult to evaluate by distance alone. Consider a king one move closer to an enemy pawn but two moves away from blocking the only available passed pawn. The first king can be "more active" geometrically and still less useful. A practical method is to identify **critical squares**: entry points, capture points, shoulders around the opposing king, and promotion paths. Then ask whether each king can arrive in time without allowing a decisive counter-operation.

The legality of king moves creates a strong asymmetry. Kings cannot occupy adjacent squares. Consequently, controlling a critical square with one's king can prohibit an enemy king from approaching even when no pawn is directly defended. This forms the basis of opposition and many king-and-pawn endings. But no rule about the distance between kings should replace the exact calculation of who must move next.

When training, distinguish three tasks: finding the king's best destination; determining whether it can reach the destination before a deadline; and determining whether the route itself creates a concession. A king can win the race but lose a pawn en route. This is why "the fastest move" is not automatically "the strongest move."

### Chapter 2 — The arithmetic of the passed pawn

A passed pawn has no enemy pawns on its own file or adjacent files ahead of it, but passing is not the same as promotion. The enemy king may stop it. A rook may check from behind. Its own king may obstruct the front square, or the pawn's advance may close a useful route. The passed pawn's strength is determined by an interaction among time, access, interference, and promotion threats.

A classical race can often be evaluated through the **square of the pawn**: the defender's king can catch an unsupported pawn if it can enter the imaginary square whose side length corresponds to the pawn's remaining distance to promotion, accounting for whose move it is and the pawn's ability to advance two squares from its starting rank. This geometrical heuristic is most reliable when kings have unrestricted routes and no checks or blockades intervene. The precise legal position always takes precedence.

The square rule is more than a mnemonic. It converts distance into an expected deadline. A passed pawn approaching promotion constrains the defender's legal plan, and that constraint may free the attacking king to capture pawns elsewhere. The pawn's value is therefore often indirect: the opponent spends moves and kingside space to prevent an event that has not yet occurred.

In exercises involving multiple passers, do not count pawns as interchangeable material units. Connected passers support each other; separated passers may stretch a king beyond its reach; a rook pawn can produce drawing exceptions because the defender has fewer squares to obstruct or approach. An apparently stronger pawn formation can become weaker if its pieces block one another or if only one file offers a non-stalemating promotion.

### Chapter 3 — Opposition, distant opposition, and corresponding squares

Opposition refers to the geometry and turn order of opposing kings, typically facing one another with a suitable number of intervening squares. In simple pawn endings, the player who must abandon a critical square may concede entry to the opposing king. But opposition is an **instrument of zugzwang**, not a talisman. It is not enough to count squares between kings; one must specify which pawn move or king route is made possible by the turn order.

The opposition has little meaning in isolation. In a position with available pawn tempi, a king may deliberately avoid taking direct opposition, using a pawn move to hand the turn back. In a position where a pawn must stay unmoved to preserve a square, the same resource may be unavailable. This is why the placement of even one distant pawn can reverse the evaluation of otherwise identical king positions.

**Corresponding squares** generalize the idea. A pair of squares can be connected by the fact that whoever occupies one forces the opponent to occupy the other, subject to the same move-order constraints. In complex pawn structures, corresponding-square systems need not follow straight lines. They form a positional relation rather than a single visible opposition.

The most useful training question is not "Do I have opposition?" but "Which critical square will be conceded when somebody must move?" If the answer changes when the active player is reversed, the position may exhibit a zugzwang phenomenon. Such claims should be established through complete legal analysis or tablebase comparison, not asserted from appearance.

### Chapter 4 — Zugzwang and triangulation

Zugzwang is a position in which the obligation to move worsens the player's situation. Chess prohibits passing, so a player may be compelled to abandon a defensive square or make an unfavorable pawn move. A common misconception is that zugzwang only occurs when the player has very few moves. The formal property depends on the value of the available moves, not their quantity.

To prove a claimed reciprocal zugzwang, compare the position with the same pieces on the same squares but the opposite side to move, ensuring both positions are legal and relevant to the rules. If the outcomes differ because of whose move it is, the example contains the crucial turn-order phenomenon. Exact tablebase probing is especially well suited to testing these claims in sufficiently small endings.

**Triangulation** is the deliberate use of a king route to return to the same strategically important square while changing the move order relative to the opponent. It spends useful tempi without surrendering the decisive blockade or entry relation. The route is generally three moves, but the underlying principle is managing the *parity* and allocation of moves.

Not every three-square king maneuver is triangulation in the instructive sense. An analysis must identify what the attacker has preserved, which defensive obligation has changed, and why the defender cannot mirror the maneuver without conceding a critical square. A beautiful diagram without those statements teaches pattern recognition but not the mechanism.

### Chapter 5 — Elementary checkmates: material is not technique

The queen-and-king versus lone-king ending is theoretically won, except for terminal stalemate or other exceptional practical complications. The queen restricts the enemy king; the friendly king closes the final escape squares; the queen delivers mate only when it is safe and legal to do so. Many learners first discover the risk of stalemate here: reducing the enemy king's mobility to zero *without checking* destroys the very result the stronger side intended.

The best practical method is systematic. Use the queen to make a smaller box, avoid stepping the queen into capture, bring the friendly king nearer, and deliver mate when all legal exits have been controlled. An exact tablebase may propose moves that a human would not choose under practical time constraints. The simplest reliable plan can be preferable to the theoretical shortest distance to mate when the latter requires unnatural geometry.

King and rook versus king is similarly won but demands closer cooperation because the rook cannot control a diagonal. The rook builds a barrier; the stronger king approaches to support it; the defender's king is pushed toward an edge. Do not chase with random rook checks: checks can waste tempi and allow the enemy king to escape the restriction. The rook should be safe from king capture, and the stronger king should ultimately make the critical squares inaccessible.

Two bishops with a king can force mate by coordinating diagonals of opposite colors. The target king is driven toward the edge and corner while the bishops cover complementary escape squares. A bishop and knight with a king can also force mate, but the correct corner has the bishop's square color, and the procedure demands far more precise coordination. Knowing that the material is winning does not teach the forcing route; recorded DTZ and DTM numbers should never be confused with an accessible human method.

### Chapter 6 — The king-and-pawn ending as a theorem laboratory

King and pawn against king is small enough to be studied exhaustively, but it contains the conceptual seeds of much richer chess. The pawn may be a winning passer or a useless body blocking the stronger king. Side to move, pawn file, king placement, immediate checks, capture, stalemate and promotion choices all matter.

A rook pawn creates especially instructive exceptions. If the defender's king reaches the promotion corner, the superior material balance may be insufficient; the attacking king cannot always drive the defender from the only critical square. Similar cautions apply to positions in which advancing the pawn produces stalemate. The presence of an extra pawn is not a certificate of a win.

In a pawn ending, a move should be classified by *what it does to the game-theoretic result*. A king move may preserve a win while another king move only draws; both may look equally "centralizing." An exact WDL source can distinguish them, after which the student should reconstruct the positional reason.

The modern computational viewpoint makes a valuable difference: it exposes the danger of teaching a rule of thumb as though it were an exhaustive law. The square rule, opposition, key squares and triangulation are compressed descriptions of recurring truths. Exact legal calculations are their test cases.

### Chapter 7 — Several pawns and the exchange of tempi

When both sides retain pawns, the game changes from a single race into a network of obligations. A pawn advance may gain space and simultaneously surrender an opposition resource. A capture can create a passer for each player. The order of exchanges determines which king penetrates.

**Breakthroughs** are pawn sacrifices that allow another pawn to escape. They are often surprising because a player trades a definite unit for the future threat of promotion. A sound explanation must calculate the opponent's best capture order; an incorrect exchange order can transform a win into a draw.

**Outside passed pawns** create a strategic distraction. The defending king is drawn away from another region, where the attacking king may capture the remaining pawns. This principle is about geometry and time, not a guarantee: if the outside passer can be caught without losing access to the remaining pawns, its value may be negligible.

When studying pawn races, write the number of available moves, the distance to promotion, and the checking possibilities explicitly. Mental counting errors are especially frequent when a pawn can make its first two-square move, when a pawn promotion gives check, or when the enemy king blocks the only promotion square.

### Chapter 8 — Rook endings and the difference between activity and material

Rook endings arise frequently because rooks are often exchanged late. They are also notoriously difficult: the defender may create checks from a distance, the stronger side may lose a tempo while sheltering its king, and a single pawn can be either decisive or irrelevant depending on its file and the rook's placement.

The most persistent practical principle is **rook activity**. A rook behind a passed pawn may support its advance or attack it; an active rook can harass the king and pawns in ways a passive rook cannot. Yet activity must be evaluated in relation to the checking geometry. A rook that gives checks may be forced into a bad square by an advancing king. Conversely, a rook behind its own pawn can be useless if the stronger king cannot escape checks.

Two classical reference ideas are commonly called the *Lucena bridge* and *Philidor defense*. The Lucena method uses a rook's lateral placement to shield the stronger king from checks while promoting a pawn; the Philidor defense holds a defensive rank until the pawn advances, then exploits checking resources. These are **teaching labels**, not claims that a random rook-and-pawn position in the generated atlas is a canonical historic diagram.

The final proof may depend on the 50-move rule or a particular promotion route. A tablebase's WDL and DTZ outcomes must be reported with that nuance. An engine evaluation alone is much less conclusive for rook endings than readers sometimes suppose.

### Chapter 9 — Bishop, knight, and the nature of fortress

Minor-piece endings are strongly shaped by color complexes, the geometry of pawn chains, and the location of the kings. Bishops control one color of squares; knights switch square colors and may attack blockaded pawns from unexpected angles. A knight can dominate a bishop in a fixed structure, while a bishop can exploit open lines and weaknesses on one color complex.

A **wrong rook pawn** is a classic drawing mechanism: a bishop that cannot control the relevant promotion corner may be unable to drive the defending king away, even when it has a spare pawn. The exception is not merely a trick. It illustrates how access to one square can matter more than material arithmetic.

Fortresses are structures in which the stronger side cannot make progress despite having more material. It is easy to announce a fortress from the static diagram; it is harder to demonstrate that no legal maneuver breaks it. This is one of the strongest arguments for tablebase evidence when material is limited, and one of the strongest arguments for caution when it is not.

A minor-piece problem should be annotated in terms of controlled squares, the speed of pawn races, and the opponent's counterplay. A move that wins a pawn may remove the very blockade required for the draw. The defender's greatest resource may be the refusal to recapture.

### Chapter 10 — Queen endings: checks, safety, and perpetual resources

Queen endings are often governed by repeated checks, exposed kings, and the timing of pawn promotion. The weaker side may be down significant material yet retain a drawing perpetual-check mechanism. The stronger side may need to give up a pawn to move the king into safety or force a queen exchange.

The queen's strength creates both opportunity and risk. It can attack distant points at once, but any unprotected queen may be subject to a skewer, discovered attack, or tactical exchange. Queen endings thus bring tactics and endgame theory into direct contact; the motifs learned in Volume I continue to operate but with much higher stakes for a single move.

The practical solver should establish whether the defending queen has checks. If so, enumerate the king's safe refuges and the possibility of forcing a queen exchange. Promotion with check, avoidance of stalemate, and intermediate checks can all reverse apparent races. In a queen-ending exercise, the winning move is often a king move or a quiet queen move rather than the first available check.

### Chapter 11 — The 50-move rule is part of the evidence

Chess positions are not fully described by piece placement alone. The FEN includes the active player, castling availability, en-passant state and a halfmove counter. The counter matters because the 50-move claim and the automatic 75-move rule can affect outcomes. A tablebase analysis of the same geometric arrangement with a different halfmove counter need not have identical practical implications.

Syzygy tablebases commonly expose WDL and DTZ separately. WDL is win–draw–loss classification, with distinctions such as cursed wins and blessed losses used to encode 50-move-rule anomalies. DTZ is distance to a *zeroing event*, principally a pawn move or capture, or to mate as defined by the tablebase convention. It is not a synonym for the number of moves until checkmate.

The Codex's generated atlas initializes the halfmove clock to zero and rejects complicated outcome categories rather than silently relabeling a cursed win as an ordinary win. Even then, students must distinguish two questions: what the position is theoretically worth, and what a particular player can achieve with the clock/history of a real game.

Remote tablebase responses must be archived together with the input FEN, query endpoint, generation code, date, and legal move cross-check. A service's return value is evidence, not a scholarly argument. A contradictory or incomplete answer should be retained for investigation, not silently omitted from the final published edition.

### Chapter 12 — From oracle output to understanding

An exact tablebase can reveal that one move preserves a win while nine other legal moves draw. That is an excellent exercise: the solver has to find the one move whose structural consequences matter. But if six moves all preserve the win, a publisher must not conceal the alternatives merely because one move was printed first.

For this reason the generated answer key lists how many moves retain the root position's WDL result. The first listed WDL-preserving move is a valid demonstration; it is not automatically the **unique** winning move, the shortest mate, or the easiest human route. A corresponding move can be evaluated by its reported DTZ, with the caveat that DTZ may be rounded or unavailable.

The human editor's next task is *causal description*. What square did the king gain? Which checking route was prevented? Why does a pawn move lose the opposition? Which rook placement creates shelter? These explanations must be independently checked, because generated material-family labels cannot establish them. The editorial gap is not hidden; it is an explicit release gate.

The most productive use of a tablebase is dialogical. Predict a move; request the actual result; challenge your own understanding; seek the smallest variation that changes the outcome. When the database contradicts a familiar rule, do not discard the rule or the database immediately. Locate the unspoken assumption: side to move, corner color, clock, piece safety, or a defender's unusual check.

### Chapter 13 — A practical calculation protocol

**First, define the objective.** Are you trying to win, hold a draw, simplify to a known position, prevent promotion, or satisfy a time constraint? Do not assume material advantage determines the objective.

**Second, identify irreversible events.** Pawn advances, captures and exchanges permanently alter what can happen. Ask which pawn can promote, which piece can be captured, and whether a particular exchange leads to a known technical ending.

**Third, map the king routes.** Who reaches which critical square? Can the defender close the path? Does approaching the pawn expose the king to checking distance?

**Fourth, identify the defender's best resistance.** In rook endings this often means side checks or a passive rank defense; in queen endings a perpetual-check route; in pawn endings the correct opposition or a pawn sacrifice. These are hypotheses requiring legal calculation.

**Fifth, stop at a stable position.** A line is not understood when it ends with "and White is clearly winning" unless the resulting ending has itself been established as winning. A move-counted mate, a fully known pawn race, or an exact tablebase probe is stronger evidence.

**Sixth, prefer reliability when choices are equivalent.** If several moves preserve the win, choose a route you can remember and execute. The shortest mathematical route is not necessarily the safest practical route, especially under time pressure.

### Chapter 14 — Why endgame scholarship remains necessary after tablebases

The advent of exhaustive endgame databases changed chess theory. Long-studied positions can now be checked in ways unavailable to earlier commentators, and errors in accepted analyses have been exposed. Yet the existence of an oracle does not eliminate the scholarly question of how knowledge should be organized and transmitted.

A database reports what happens under its rules; it does not automatically know which human concepts give that result explanatory force. A strong educational work must connect exact outcomes to transferable methods, identify historical claims accurately, and place counterexamples beside rules of thumb. It must also recognize that not all positions in a modern game fall within the size of the available tablebases.

The Chess Codex therefore keeps three registers. The **formal register** contains reproducible positions, legal moves and exact endgame certificates. The **explanatory register** contains original prose about mechanisms and practical decision-making. The **historical register** contains only attribution and historiography supported by identified editions and primary sources. These registers interact but cannot substitute for one another.

### Afterword — Practice as discovery

The endgame is the place where every additional move has a sharply visible price. A king's tempo, a pawn's step, a rook's checking distance, and a queen's refuge can each define the difference between a win and a draw. Mastery does not mean memorizing every endgame position; it means learning which variables matter, recognizing when exact knowledge is required, and making plans that resist the opponent's best reply.

Use the atlas by hiding the WDL label. State your target result, your first move, and the opponent's most irritating reply. Only then inspect the tablebase certificate. When your answer differs, do not merely replace your move with the printed one: find *why* the alternative failed. That investigation is the heart of endgame thought.

---

## Independent research and review questions

1. Which conditions justify the square-of-the-pawn rule, and which types of interference invalidate the visual shortcut?
2. Why does a rook pawn so often produce exceptions to otherwise general winning rules?
3. How can one formally test a claim of reciprocal zugzwang?
4. What is the minimal critical information omitted by a diagram that shows pieces but not the side to move?
5. Which additional game-state variables besides side to move can change a theoretical evaluation?
6. Why does DTZ not equal DTM, even if both are numbers attached to an exact tablebase position?
7. What evidence would be required to establish a human annotation as more than a plausible story?
8. How should a teaching book represent an exercise with three equally winning moves?
9. Why can a strategically active rook fail to win in a theoretically drawn rook endgame?
10. How should historical authorship be handled when several named classical methods predate modern publication?

## Note on historiography and evidence

The reading bibliography and authoritative machine interfaces are listed in SOURCES.md. This manuscript is newly written for Chess Codex and does not reproduce protected endgame analyses from third-party books. Its conceptual chapters are a working editorial draft, not a claim that every thematic statement has been through specialist peer review. Formal WDL certificates for generated positions are kept separately from the human explanatory narrative.

# Volume IV — Ten editorial curricula and what the algorithms can prove

**Each book asks for a strategic choice and a serious counterplan. The algorithm verifies the stated structural fact, not its best strategic exploitation.**

## Book 01 — Isolated pawns
An isolated pawn has no pawn of the same color on either neighboring file. This is a feature, not a verdict. It can offer a semi-open file, piece activity, and possible central breaks even as it becomes a blockadable fixed target. The solver identifies the pawn, the reachable blockade square, defending pieces and possible pawn breaks. The source position may contain isolated pawns for both players; the witness lists each rather than pretending that one color has the only weakness.

## Book 02 — Doubled pawns
Two or more friendly pawns on one file can create weak front/rear pawns but also open neighboring files and control useful squares. The solver must identify the file and calculate whether the structure is stable or can be undoubled. Mere doubled-pawn detection does not justify the judgement "bad pawns"; engine evidence, piece activity and pawn exchanges determine the practical merits.

## Book 03 — Passed pawns
A passed pawn has no enemy pawns ahead of it on its own file or the neighboring files. The definition is independent of whether the pawn can advance safely. The solver identifies each passer, blockaders, nearby enemy king and rook placement. A passed pawn can be a decoy, a genuine promotion threat or a positional liability; identifying its status is the first step, not the answer.

## Book 04 — Wing majorities
A pawn majority on the kingside or queenside changes the ability to create a passer if the pieces cooperate and no tactical blockade is decisive. The algorithm compares three files per wing and reports the counts. It does not assert that a majority can be converted. The solver's task is to identify a possible liquidation and the opponent's most plausible restraining plan.

## Book 05 — Rooks on open or semi-open files
A rook has a possible line when its file is free of friendly pawns (semi-open); it is fully open when neither side has pawns on that file. Access to a file may matter less than the ability to penetrate a square on that file. The solver examines entry squares, counter-occupation and whether a rook exchange is a useful simplifying decision.

## Book 06 — Advanced, pawn-supported knight outposts
A pawn-supported knight on the opponent's half that cannot be attacked by remaining enemy pawns is a useful *outpost candidate*. A pawn may be able to move to challenge it only after structural changes, and a bishop can sometimes exchange it. The witness says exactly which pawn supports the knight and which pawn attacks were evaluated; the label is not proof the outpost survives every exchange.

## Book 07 — Bishop-pair material imbalance
The presence of two bishops for one side and fewer than two for the other is a verifiable imbalance. It may be decisive in an open position and unimportant in a blocked pawn chain. The solver identifies the bishop color complexes, pawn fixedness and prospective exchange candidates. No point value for the pair is asserted absent evidence.

## Book 08 — Local king pawn shelter
A deficient immediate pawn screen near a king is a measurable geometric signal, not a proof of an attack. The algorithm records a defined local shield count. The solver must check whether lines are open, checks are available and central play may be a more important priority. The score is deliberately not called a universal king-safety evaluation.

## Book 09 — Central pawn tension
Central pawn tension means that a central-file pawn can legally capture an enemy pawn or remains in an unresolved contact. A capture may release long-term pressure or transform the center; the solver compares retaining tension to taking or reinforcing the pawn. The algorithm reports immediate legal pawn-capture witnesses only, avoiding invented latent threats.

## Book 10 — Pawn islands
A pawn island is a contiguous run of files occupied by one side's pawns; two separated runs are two islands even if several pawns occupy one file. Extra islands can mean additional targets but may be offset by piece activity or a healthy majority. The solver identifies each island and considers ways to unite, simplify or induce a new isolated pawn.

## Publication standard

For all ten books, the final critical edition must describe the feature's causal role in the **specific position**, a strong plan for each player, a defensive resource, the tactical limitations of the proposed plan, and any transition into a meaningful endgame. Structural witness data alone is not a scholarly annotation. Never conflate a chess-engine score, a game outcome, or the popularity of a source move with a proof of its strategic necessity.

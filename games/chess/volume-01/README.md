# Volume I — The Encyclopedia of Chess Tactics

**Critical edition, ten-book architecture. Target 10,000 unique, validated exercises, each with separate answer and print-card representation.**

## Books

| Book | Theme family | Source tag selection (not an editorial verdict) |
|---|---|---|
| 01 | Forks, pins, skewers | fork, pin, skewer |
| 02 | Discovered attacks, double checks | discoveredAttack, doubleCheck |
| 03 | Deflection and decoy | deflection, attraction, capturingDefender |
| 04 | Interference and overloading | interference, xRayAttack, trappedPiece |
| 05 | Clearance, intermediate and quiet moves | clearance, intermezzo, quietMove |
| 06 | Mating nets and king attacks | mate, mateIn1, mateIn2, mateIn3, kingsideAttack |
| 07 | Pawn tactics, breakthroughs, promotion | promotion, underPromotion, advancedPawn |
| 08 | Sacrifices and material imbalances | sacrifice, crushing, advantage |
| 09 | Defense, counterattack, tactical drawing resources | defensiveMove, equality, hangingPiece |
| 10 | Compound tactics and deep calculation | long, veryLong, middlegame, endgame |

Within every book, place exercises in three broad rating bands. Include a non-spoiling index, complete SAN/UCI solutions, printable board diagrams, and a lesson on *why* candidate moves and defenses matter.

## How to read

1. Identify checks, captures, and forcing threats.
2. List the opponent's strongest *defenses*, not merely the reply you hope for.
3. Calculate until the final position can be evaluated.
4. Compare your line to the independently replayable key.
5. Write one sentence about the tactical **mechanism**, not only the result.

## Selection caveat

The supplied pipeline can assemble and legally validate candidate positions from Lichess's CC0 puzzle export. Lichess thematic classifications and solution lines are third-party data. The label “verified” must always specify **which gate** passed: legal replay, engine review, thematic human review, page proof, etc.

## Publication files

The build produces per-book:
- \`problems.md\`: self-contained problem statements, FEN, source reference.
- \`solutions.md\`: SAN and UCI solution, full replay, motif hypothesis, provenance and computable tactical commentary.
- \`puzzles.jsonl\`: replayable machine-readable source records.
- \`puzzles.pgn\`: PGN of exactly the displayed puzzle-line moves, including SetUp and FEN.
- \`problems.pdf\`, \`solutions.pdf\`: A4 print editions.
- \`cards.pdf\`: 4-per-page A6 cut cards, fronts plus mirrored backs.
- \`qa.json\`: exact counts, exclusions, engine metadata, and publication warnings.

Original detailed pedagogy is in [the opening chapters](../editorial/THEORY_OF_TACTICS.md).
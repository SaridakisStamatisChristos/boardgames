# Volume II — Ten-book editorial and analytical guide

**Working book-level companion to THE THEORY OF ENDGAMES.** The numbered examples will be filled from the independently verified position corpus. No fabricated WDL, DTM, game attribution, or critical continuation is permitted.

## Book 01 — Queen Against a Lone King

A queen and king can force checkmate against a lone king, but every legal move needs a purpose. The queen is a barrier, and the king supplies the final blockade. These are different roles. The queen can often cut off entire files or ranks, yet if it moves too close to the enemy king without support, it may be attacked. The strongest side's king should advance while the enemy king's mobility is restricted.

**Instructional sequence:** First learn to draw a rectangular cage with the queen; then practise moving the cage toward the edge; then bring the friendly king to a useful position; finally deliver a checking move that covers every remaining flight square. Include negative examples in which a queen move leaves the enemy king with no legal move while failing to give check, producing stalemate.

**Questions to test:** Which queen moves maintain a win? Which create stalemate immediately? Is a checking move necessary? Does a king move improve the geometry without allowing an escape?

**Evidence gate:** A Syzygy WDL result demonstrates whether the move preserves the win; a 50-move-safe conversion line and a human explanation are separate assertions. DTM-optimality cannot be inferred from DTZ alone.

## Book 02 — Rook Against a Lone King

The rook's rank-and-file control is powerful but incomplete. Unlike a queen, it does not cover diagonal approaches, so the mating technique depends more heavily on king support. The rook cuts the board; the king takes squares away; the two cooperate to force a border. A program that merely chooses a legal rook check may be technically winning but pedagogically unhelpful.

**Instructional sequence:** Rook barrier, king approach, opposition at a distance, restriction of the defender on the edge, and final mate. Add examples where moving the rook too far from its own king allows the defending king to attack it. The rook's *safety* is not a cosmetic detail: losing it would collapse the win.

**Questions to test:** Is the defender's king contained? What is the rook's checking distance? Which king square is genuinely critical? Does the move preserve a win while making the execution more awkward?

**Evidence gate:** Complete legal-move probe; avoid claiming the printed key is the only winning move when many moves preserve WDL.

## Book 03 — Bishop and Knight Mate

Bishop and knight mate is a study in different movement geometries. The bishop controls a color complex, the knight controls a changing set of points, and the king supplies the greatest practical share of the confinement. The final mating corner is of the bishop's color. This simple fact does not provide the whole route, which requires steering the defender away from the wrong corner.

**Instructional sequence:** Differentiate correct and incorrect target corners; map the king's flight squares; show how bishop and knight control complementary routes; rehearse the transition from wrong corner to the correct edge and the final net.

**Questions to test:** What should the stronger side's king accomplish now? Does the knight move retain the enclosure? Are side changes or checking moves consistent with the mating plan? Can the 50-move constraint become relevant?

**Evidence gate:** Exact Syzygy WDL and DTZ are necessary but not sufficient for a rigorous move-by-move teaching line. Full conversion and precise historical attributions belong to editorial review.

## Book 04 — Two-Bishop Mate

Two bishops on opposite-colored squares form a broad diagonal lattice; they can restrict the lone king, but they still need support from the attacking king. Their cooperation makes the ending easier in principle than bishop and knight, yet careless moves can accidentally release the king to the center.

**Instructional sequence:** Start with opposing diagonals and the nature of paired bishops; build a restriction net; practise keeping the target king near the edge; show the role of a waiting move; complete the checkmate without relying on unjustified patterns.

**Questions to test:** Which escapes are controlled by which bishop? Which bishop would become vulnerable after a candidate move? Why can a non-checking move tighten the net more effectively than a check?

**Evidence gate:** B+B versus K is chosen with bishops on opposite color complexes, or the generated position is rejected. Same-color bishops must never be presented as the standard two-bishop forced mate.

## Book 05 — King and Single Pawn

The smallest pawn ending is an extraordinary theoretical laboratory. The pawn's rank, file, relation to the kings, and side to move jointly determine the outcome. Rules of thumb—square of the pawn, opposition, key squares—compress these facts but do not replace proof.

**Instructional sequence:** Pawn square and catchability; king access and key squares; defending king's blockade; rook-pawn exceptions; promotion with check; stalemate traps; appropriate use of pawn tempi.

**Questions to test:** Can the defender reach the pawn's path in time? Does advancing the pawn alter the critical squares? Is the enemy king trapped in a rook-pawn corner? Is the move-order resource exhausted?

**Evidence gate:** Classify exact WDL for the entire legal move set. Do not treat a rule's apparent fit as a correctness certificate, and do not conflate DTZ and DTM.

## Book 06 — Opposed Pawns and King Races

One pawn on each side creates a rich class of races and tactical transitions. Capturing first is not always correct. A pawn may become a decoy, a promotion may give check, and an apparently losing pawn move may preserve the draw by making the stronger side's king choose between two duties.

**Instructional sequence:** Direct races; attacking and blocking pawn routes; use of a checking promotion; opposition with available pawn tempi; converting the race into a one-pawn ending; perpetual counterpromotion threats when they are possible.

**Questions to test:** How many moves remain to promotion, counting a possible first double move? Does the pawn promote with check? Can the opponent simplify to a winning king-and-pawn ending? Does one king have access to the other's pawn?

**Evidence gate:** Each generated instance must be evaluated with both the pawn counters and the side to move specified. A FEN with a pawn illegally on its first or eighth rank is invalid.

## Book 07 — Rook and Pawn Against Rook

A rook and pawn versus rook is not automatically won. King shelter, defensive checking distance, pawn file, rook activity and the relative placement of all four major units determine the actual result. "Lucena" and "Philidor" should denote concrete analytical methods, never be appended automatically as labels to random positions.

**Instructional sequence:** Placement of the rooks relative to the pawn; attacking king's support; checking from behind and from the side; defensive rank; the bridge concept; dangerous pawn advances; promotion versus perpetual checking.

**Questions to test:** Does the defender retain checks? Is the pawn too far advanced for the attacker to shelter the king? Can the stronger side interpose the rook? Can the defender exchange rooks into a drawn pawn ending?

**Evidence gate:** Local five-piece Syzygy with WDL and DTZ. Source-based attribution to historical named examples requires a distinct bibliographical audit.

## Book 08 — Bishop and Pawn Against Bishop

Bishop endings are structured by color complexes and the route available to the king. An extra pawn may be decisive, but wrong-rook-pawn patterns, opposite-colored bishops and blockade geometry often defeat crude material evaluations.

**Instructional sequence:** Bishop color and control; blockade squares; king entry into the pawn's path; the pawn's file; opposite-color fortress logic; forcing a bishop exchange; transition to lone king-and-pawn endings.

**Questions to test:** Can the defending bishop sacrifice itself for the only dangerous pawn? Does the stronger bishop influence the required promotion square? Is the king able to infiltrate without giving up its own blockade?

**Evidence gate:** If the tablebase finds a draw, do not call it a win merely because material is superior. If multiple moves draw, the answer key must say so.

## Book 09 — Queen and Pawn Against Queen

The queen's capacity for checks and distant attacks makes a seemingly trivial pawn extra complicated. The stronger side may spend several moves sheltering the king instead of pushing the pawn. The defender's best chance may be perpetual check or a forced queen exchange.

**Instructional sequence:** Queen checks and king escape routes; safe queen exchange; promotion with check; advanced-pawn motifs; defending queen's skewer threats; avoiding a drawn queen-ending fortress.

**Questions to test:** Which checks are genuinely forcing? Can the defending queen maintain a checking circuit? Does promotion leave the pawn or queen vulnerable? Is a waiting king move safer than a direct pawn push?

**Evidence gate:** Record tablebase WDL, the full list of legal replies, and the clock convention. Do not describe a draw as "perpetual check" without an actual line establishing that mechanism.

## Book 10 — Rook and Bishop Against Rook

Rook and bishop versus rook demonstrates how material superiority can be insufficient to break a fortress. The defender may keep the rook active, use a safe checking pattern, or hold a line the stronger king cannot cross. Some configurations are won by forcing a tactical separation, but such claims require exact proof.

**Instructional sequence:** Material imbalance and the nature of the defensive fortress; the weaker rook's checking possibilities; the attacking king's shelter; preserving the bishop's influence; transition to a rook exchange; 50-move complications and cursed wins.

**Questions to test:** What happens when the defender checks? Does the attacking bishop cover a truly critical square? Can the defender force an exchange into an insufficient-material ending? Would a different side to move alter the result?

**Evidence gate:** Only the five-piece KRB versus KR family belongs to this local Syzygy edition. Six-piece rook-with-two-pawn material is reserved for a later expansion with independent six-piece tablebases.

---

## Consistency, pedagogy, and publication protocol

Every generated position receives a permanent exercise ID derived from a hash of the full FEN. Position equality is not merely visual: the active color, castling and en-passant fields, and halfmove/fullmove counters matter. The reader-facing diagram must identify the active side. The source and answer key may contain multiple WDL-preserving moves. If the primary move happens to be the first one returned by a deterministic search of the tablebase, that ordering is an editorial selection, not proof of uniqueness.

The answer book should provide at least one defensible move, count all WDL-preserving alternatives, report the exact result and DTZ, and separately label explanatory narrative as editorial. Where a complete line is sampled, it must replay legally. Under no circumstances may a tablebase's DTZ be relabeled as an exact DTM count.

A complete critical edition must eventually add **specific causal explanations for each selected position**, not repeat a material-family generality. The planned human reviewer should check the claimed mechanism, best defense, alternative solutions, potential draw claims, and reader difficulty. The publisher must check all page proofs and duplex card orientation.

These notes are original curriculum architecture. They do not copy the analytical contents, solutions or positions of copyrighted endgame collections.
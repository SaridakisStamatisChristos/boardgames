# Chapter 4 — Material, Mobility, and the Value of Time

**Chapter identifier:** CH-01-04  
**Prerequisite:** CH-01-03, with the king-safety reasoning of Chapters 1–2 retained.  
**Learning objectives:** Keep a net material ledger; distinguish teaching values from exact outcomes; compare available moves with useful activity; count development and tempi without treating them as currency; test captures against forcing replies; identify the limits of a historical illustration.

<!-- PROSE_START -->

## 4.1 Three accounts of the same position

A player who can generate legal moves still needs a reason to prefer one to another. Material offers the first accessible comparison: keeping more fighting units usually creates more possibilities. Mobility asks whether those units can reach useful squares. Time asks whether they can do so before the opponent acts. These questions interact, but combining them too soon produces an attractive mistake: assuming that enough points, enough squares, or enough threats must automatically mean a good position.

Chapter 1 established the difference between movement geometry and legality. Chapter 2 made a mating claim answer every legal defense, and Chapter 3 made that argument reconstructible. Here we add evaluation while preserving those standards. Numerical estimates help select candidates; legal variations decide whether a concrete justification survives. A player should be able to say both what appears promising and what evidence would overturn that impression.

We will keep three accounts. The inventory records the pieces and pawns remaining. The activity account records their present tasks and access to useful squares. The urgency account records threats and the order of moves. None is a substitute for the position itself. The discipline is to move between them deliberately: begin with a simple inventory, locate the active forces, and ask which immediate reply could make the inventory irrelevant.

## 4.2 Material values are a teaching scale

A useful elementary convention assigns one unit to a pawn, approximately three to a knight or bishop, five to a rook, and nine to a queen. These are comparative estimates, not payments awarded during play. Checkmate ends the game regardless of the remaining total. The king therefore has no exchange price: it cannot be traded, captured legally, or sacrificed in return for sufficient material elsewhere. [SRC-0001, Articles 1.4.1, 3.9.2 and 5.1.1]

| Unit | Elementary teaching value | First limitation |
|---|---:|---|
| Pawn | 1 | Its file, advance, protection and promotion prospects matter. |
| Knight | 3 | Its access to stable squares and targets matters. |
| Bishop | 3 | Open diagonals and accessible color complexes matter. |
| Rook | 5 | Open files, entry squares and coordination matter. |
| Queen | 9 | Exposure to attacks and cooperation with other forces matter. |
| King | No exchange price | Its safety constrains legality; its activity can matter greatly. |

Do not infer that three pawns always replace a minor piece, or that two rooks always outperform a queen. The scale suggests comparisons worth investigating. Three scattered pawns facing an immediate king attack may offer little help; connected advanced pawns may impose urgent demands. The relevant question is what the units can do under the actual conditions, including the next move, rather than whether a classroom sum balances.

This distinction also belongs to the history of computer chess. In his 1950 paper, Claude Shannon illustrated an approximate evaluation using material weights alongside positional features. He explicitly treated such evaluation as an approximation and discussed extending analysis through unstable exchanges. His example is evidence for a method of estimation, not a proof that one fixed table solves chess. Our instructional scale is similarly conditional. [SRC-0011, §§3–4]

An estimate can be useful without being exact. A map that omits individual trees still helps a traveler choose a route, provided the traveler does not mistake a drawn line for a bridge that is actually present. In chess, the missing bridge is often a legal recapture, an escape square, or a forcing check. The material scale should direct attention toward those questions, then yield when calculation supplies a more precise answer.

## 4.3 Count what remains and what changes

<!-- DIAGRAM_START POS-0038 -->

**POS-0038 — Equal teaching inventory does not establish equal prospects. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | · | ♝ | ♛ | · | ♜ | ♚ | · |
| 7 | ♟ | ♟ | ♟ | ♞ | · | ♟ | ♟ | ♟ |
| 6 | · | · | · | ♟ | · | · | · | · |
| 5 | · | · | · | · | ♟ | · | · | · |
| 4 | · | · | ♗ | · | ♙ | · | · | · |
| 3 | · | · | · | ♙ | · | ♘ | · | · |
| 2 | ♙ | ♙ | ♙ | · | · | ♙ | ♙ | ♙ |
| 1 | ♖ | · | · | ♕ | · | ♖ | ♔ | · |

White: Kg1, Qd1, Ra1, Rf1, Bc4, Nf3, Pa2, Pb2, Pc2, Pf2, Pg2, Ph2, Pd3, Pe4. Black: Kg8, Qd8, Ra8, Rf8, Bc8, Nd7, Pe5, Pd6, Pa7, Pb7, Pc7, Pf7, Pg7, Ph7.

```fen
r1bq1rk1/pppn1ppp/3p4/4p3/2B1P3/3P1N2/PPP2PPP/R2Q1RK1 w - - 0 1
```

<!-- DIAGRAM_END POS-0038 -->

**EXAMPLE-0038.** Each army contains eight pawns, one knight, one bishop, two rooks and a queen. Under our convention, each totals thirty-three units. Both sides have already lost a knight and a bishop relative to the initial inventory of thirty-nine. Counting the pieces on the board is usually safer than reconstructing an imagined capture history from the captured pieces beside a real board.

Equal totals establish equal inventory under the chosen weights. They do not establish equal position. White's bishop stands on c4 and knight on f3; Black's bishop stands on c8 and knight on d7. These placements create different routes and obstructions. Before deciding whose activity is preferable, inspect actual targets, possible pawn breaks, and king safety. The diagram does not come with an asserted engine evaluation or a claim that one side can force a win.

There are two useful bookkeeping perspectives. An absolute inventory lists the remaining material for each side. A relative ledger subtracts the opponent's total from one's own. During a combination, the relative change is the value taken minus the value lost. If a bishop captures a rook and is then recaptured by a pawn, the ledger gains five and loses three. The recapturing pawn remains on the board; it has not also been spent merely because it moved.

<!-- DIAGRAM_START POS-0039 -->

**POS-0039 — A bishop-for-rook exchange ledger. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | · | · | ♚ | · |
| 7 | · | · | · | · | · | ♟ | · | · |
| 6 | · | · | · | · | ♜ | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | ♗ | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | · |
| 1 | · | · | · | · | ♖ | · | ♔ | · |

White: Kg1, Re1, Bc4. Black: Kg8, Re6, Pf7.

```fen
6k1/5p2/4r3/8/2B5/8/8/4R1K1 w - - 0 1
```

<!-- DIAGRAM_END POS-0039 -->

**EXAMPLE-0039.** The illustrative sequence is `Bxe6 fxe6`. White's bishop takes Black's rook; Black's f-pawn takes that bishop. White initially has a rook and bishop against rook and pawn, an inventory advantage of two. After the sequence White has a rook against a pawn, an advantage of four. The change in the relative ledger is two units. This is the conventional gain of the exchange, not a gain of five units with no cost.

The word exchange has two related uses. Any reciprocal capture can be an exchange of pieces. Winning the exchange usually means obtaining a rook for a minor piece. Neither expression by itself specifies the final evaluation. Here the sequence illustrates accounting, not a proof that Black must recapture or that this is White's uniquely best move. Other legal choices exist, including a capture by White's rook. A teaching example becomes misleading when an illustrative response silently becomes a forced response.

Always finish the local transaction before announcing the gain. If the capturing piece remains en prise, if an intermediate check changes the order, or if a final recapture exposes another target, the first capture is only an entry in an unfinished ledger. The practical stopping point is a position where immediate forcing replies have been examined and the surviving inventory can be counted reliably. Later calculation chapters will make that stopping rule more systematic.

## 4.3.1 Equal sums can conceal different armies

A bishop and a knight have the same elementary weight but do not cover the same squares. A bishop remains on one color complex and can influence distant parts of an open board. A knight can change color and reach squares beyond intervening units, but crossing the board normally requires several moves. Which feature matters depends on the pawn arrangement, the location of targets and the availability of secure destinations. The shared number is permission to compare their work, not permission to ignore it.

Similarly, a rook and pawn have the same nominal total as two minor pieces. The rook may exploit an open file and attack pawns from behind; the minors may coordinate against squares the rook cannot hold alone. The king's location can change the comparison again. Before exchanging into such an imbalance, reconstruct the position after the exchange and identify each side's next useful action. An equal sum does not imply an equal quantity of accessible threats.

This also explains why exchanging pieces when ahead in material is a conditional practical guideline. Exchanging an active enemy attacker can reduce risk and make the remaining advantage easier to use. Exchanging your only defender can instead permit mate. Exchanging pawns may remove the resources needed to win an ending, while exchanging a blockading piece may release a passed pawn. The word simplify must identify which difficulties disappear and which new ones remain.

A sound exchange decision therefore has two ledgers: the immediate material transaction and the resulting distribution of tasks. Ask which piece guards the king, which restrains a pawn, and which can reach the next entry square. If a defender is exchanged, another unit may inherit its responsibility but be too slow to fulfill it. The transaction can be arithmetically level while changing the urgency account dramatically. Later chapters on transitions and endgames will develop this comparison in concrete families of positions.

## 4.4 A capture can increase the inventory and lose the game

<!-- DIAGRAM_START POS-0040 -->

**POS-0040 — A pawn capture permits immediate mate. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | ♜ | · | ♚ | · |
| 7 | · | ♟ | · | · | · | ♟ | · | · |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | ♕ | · | · | · | · | · | · |
| 2 | · | · | · | · | · | ♙ | ♙ | ♙ |
| 1 | · | · | · | · | · | · | ♔ | · |

White: Kg1, Qb3, Pf2, Pg2, Ph2. Black: Kg8, Re8, Pb7, Pf7.

```fen
4r1k1/1p3p2/8/8/8/1Q6/5PPP/6K1 w - - 0 1
```

<!-- DIAGRAM_END POS-0040 -->

**EXAMPLE-0040.** White can take the pawn on b7 with the queen. The move is legal, and it improves White's material count by one. Nevertheless, after `Qxb7 Re1#` the game is over. The rook checks along the first rank. White's own pawns occupy f2, g2 and h2; the queen on b7 can neither capture the rook nor interpose on the checking segment; and the king has no legal flight. The apparent gain is subordinate to a complete mating argument.

Calling this a poisoned pawn describes a conditional fact: accepting the offered material in this position permits a decisive reply. It does not mean that the pawn possesses an intrinsic tactical property. Its danger comes from the relation between the capture, the displaced queen, the exposed first rank and the king's blocked exits. A different arrangement can remove that relation while leaving the same pawn apparently available.

<!-- DIAGRAM_START POS-0041 -->

**POS-0041 — An escape square changes the poisoned-capture calculation. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | ♜ | · | ♚ | · |
| 7 | · | ♟ | · | · | · | ♟ | · | · |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | ♕ | · | · | · | ♙ | · | · |
| 2 | · | · | · | · | · | · | ♙ | ♙ |
| 1 | · | · | · | · | · | · | ♔ | · |

White: Kg1, Qb3, Pg2, Ph2, Pf3. Black: Kg8, Re8, Pb7, Pf7.

```fen
4r1k1/1p3p2/8/8/8/1Q3P2/6PP/6K1 w - - 0 1
```

<!-- DIAGRAM_END POS-0041 -->

**EXAMPLE-0041.** Move White's f-pawn from f2 to f3, leaving everything else as shown. Now `Qxb7 Re1+ Kf2` is legal. The square f2 has become available, and the rook on e1 does not attack it. This refutes the earlier claim of immediate mate. It does not prove that taking the pawn is the best move, that White wins, or that Black has no other resources. A counterexample must be read at the strength it actually establishes.

The distinction is valuable over the board. A remembered pattern should trigger verification, not replace it. In the first position, even a modest preparatory move such as `h3` permits `...Re1+ Kh2`, so the immediate mating mechanism no longer works in that line. Yet moving a pawn in front of the king can create other weaknesses. The correct lesson is to inspect the actual escape and the opponent's alternatives, not to adopt a universal command to make an escape square before every capture.

These paired positions show why evaluation should retain a hierarchy of evidence. A terminal result proved from the legal replies is stronger than a numerical estimate. A legal defensive resource is enough to disprove a claimed immediate mate. A strategic conclusion about the whole position requires additional argument. Treating all three as the same kind of statement is a common source of exaggerated annotations and practical blunders.

## 4.5 Mobility: available moves and useful work

Mobility can mean a precise count of legal destinations for a specified piece, or a broader judgment about freedom of action. Keep these meanings separate. Counting destinations requires a position, a side to move, and a defined unit. Calling a piece active additionally requires a purpose: pressure against a target, support for an advance, control of an entry square, or timely assistance to the king. A move to an irrelevant square increases a count without necessarily improving the position.

<!-- DIAGRAM_START POS-0042 -->

**POS-0042 — A pawn move releases a bishop. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | ♞ | ♝ | ♛ | ♚ | ♝ | ♞ | ♜ |
| 7 | ♟ | ♟ | ♟ | ♟ | ♟ | ♟ | ♟ | · |
| 6 | · | · | · | · | · | · | · | ♟ |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | ♙ | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | ♙ | ♙ | ♙ | · | ♙ | ♙ | ♙ | ♙ |
| 1 | ♖ | ♘ | ♗ | ♕ | ♔ | ♗ | ♘ | ♖ |

White: Ke1, Qd1, Ra1, Rh1, Bc1, Bf1, Nb1, Ng1, Pa2, Pb2, Pc2, Pe2, Pf2, Pg2, Ph2, Pd4. Black: Ke8, Qd8, Ra8, Rh8, Bc8, Bf8, Nb8, Ng8, Ph6, Pa7, Pb7, Pc7, Pd7, Pe7, Pf7, Pg7.

```fen
rnbqkbnr/ppppppp1/7p/8/3P4/8/PPP1PPPP/RNBQKBNR w KQkq - 0 2
```

<!-- DIAGRAM_END POS-0042 -->

**EXAMPLE-0042.** This position follows `1. d4 h6` from the initial array. White's c1-bishop now has five legal moves: to d2, e3, f4, g5 and h6, the last capturing Black's pawn. Initially it had none. The pawn advance opened the diagonal; it did not make the bishop itself move. Thus pawn play can increase another piece's options, and a development plan may begin by clearing a route rather than immediately moving the piece that needs improvement.

A mobility count must include occupancy. The bishop does not slide through its own d2-pawn in the starting position. Nor may it continue through a captured enemy piece as though that piece were transparent. Here h6 is an endpoint containing a capturable pawn. The count of five does not evaluate the wisdom of each destination. An exposed bishop on the edge and a bishop supporting the center may serve very different purposes even when both moves are legal.

<!-- DIAGRAM_START POS-0043 -->

**POS-0043 — Central knight: eight legal destinations. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | · | · | · | ♚ |
| 7 | · | · | · | · | · | · | · | ♟ |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | ♘ | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | ♙ | · | · | · | · | · | · | · |
| 1 | · | · | · | · | · | · | · | ♔ |

White: Kh1, Nd4, Pa2. Black: Kh8, Ph7.

```fen
7k/7p/8/8/3N4/8/P7/7K w - - 0 1
```

<!-- DIAGRAM_END POS-0043 -->

<!-- DIAGRAM_START POS-0044 -->

**POS-0044 — Corner knight: two legal destinations. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | · | · | · | ♚ |
| 7 | · | · | · | · | · | · | · | ♟ |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | ♙ | · | · | · | · | · | · | · |
| 1 | ♘ | · | · | · | · | · | · | ♔ |

White: Kh1, Na1, Pa2. Black: Kh8, Ph7.

```fen
7k/7p/8/8/8/8/P7/N6K w - - 0 1
```

<!-- DIAGRAM_END POS-0044 -->

**EXAMPLE-0043.** The knight on d4 has eight legal destinations: b3, b5, c2, c6, e2, e6, f3 and f5. **EXAMPLE-0044.** The knight on a1 has only b3 and c2. The reduced reach at the edge is a geometric reason for the familiar preference for central knight activity. The additional pawns keep these from being bare king-and-knight dead positions; they are not tactical targets used to prove an evaluation.

Centralization is a preference with conditions. A central square that can be driven away, exchanged unfavorably, or occupied only at the cost of mate may be inferior to a modest peripheral square that performs a necessary task. Similarly, a bishop's long diagonal matters only if relevant squares along it are accessible. One should not award activity for a ray stopped immediately by a friendly pawn or for pressure against a target that can disappear with gain of time.

<!-- DIAGRAM_START POS-0045 -->

**POS-0045 — A rim knight still has a concrete resource. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | · | · | · | · |
| 7 | · | · | · | · | · | · | · | · |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | ♚ | · | · | · | · | · |
| 4 | · | · | · | ♜ | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | · |
| 1 | ♘ | · | · | · | · | · | · | ♔ |

White: Kh1, Na1. Black: Kc5, Rd4.

```fen
8/8/8/2k5/3r4/8/8/N6K w - - 0 1
```

<!-- DIAGRAM_END POS-0045 -->

**EXAMPLE-0045.** The corner knight has the concrete resource `Nb3+`, checking Black's king and attacking the rook on d4. One legal continuation is `Nb3+ Kc4 Nxd4 Kxd4`, leaving only the kings. White has not won a free rook: the knight is recaptured. The line instead illustrates why a locally restricted piece can still force an important transformation, and why net accounting must continue beyond the attractive capture. No claim is made that the king reply shown is Black's only move.

Counting mobility therefore supplies evidence about flexibility, not a universal ranking algorithm. A piece with many destinations can be tactically trapped if every safe-looking move abandons a vital duty. A piece with few destinations can be valuable if one of them gives a decisive check. When comparing two pieces, ask first which task matters and then whether each can accomplish it in time. The number of squares becomes informative within that task, rather than an isolated score.

## 4.6 Time means opportunities, not seconds

A tempo is a move opportunity considered in relation to a plan. Gaining a tempo normally means accomplishing something useful while inducing the opponent to spend a move on a response that does less for the opponent's own aims. This is distinct from time on the clock. A player can use many minutes to find a move that gains a tempo, or play instantly and lose several opportunities through repeated retreats.

Development is the process of bringing forces into effective participation, particularly during the opening. Moving a knight from its starting square is often development; moving the same knight repeatedly is not automatically additional development. Castling may improve king safety and connect the rooks, but it is still a move whose usefulness depends on the position. A pawn advance can prepare development without itself being the emergence of a minor piece. These distinctions prevent misleading totals.

<!-- DIAGRAM_START POS-0046 -->

**POS-0046 — Queen pursuit and development are not identical counts. Black to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | ♞ | ♝ | · | ♚ | ♝ | · | ♜ |
| 7 | ♟ | ♟ | ♟ | · | ♟ | ♟ | ♟ | ♟ |
| 6 | · | · | · | · | · | ♞ | · | · |
| 5 | ♛ | · | · | · | · | · | · | · |
| 4 | · | · | · | ♙ | · | · | · | · |
| 3 | · | · | ♘ | · | · | ♘ | · | · |
| 2 | ♙ | ♙ | ♙ | · | · | ♙ | ♙ | ♙ |
| 1 | ♖ | · | ♗ | ♕ | ♔ | ♗ | · | ♖ |

White: Ke1, Qd1, Ra1, Rh1, Bc1, Bf1, Nc3, Nf3, Pa2, Pb2, Pc2, Pf2, Pg2, Ph2, Pd4. Black: Ke8, Qa5, Ra8, Rh8, Bc8, Bf8, Nf6, Nb8, Pa7, Pb7, Pc7, Pe7, Pf7, Pg7, Ph7.

```fen
rnb1kb1r/ppp1pppp/5n2/q7/3P4/2N2N2/PPP2PPP/R1BQKB1R b KQkq - 2 5
```

<!-- DIAGRAM_END POS-0046 -->

**EXAMPLE-0046.** The legal opening sequence is `1. e4 d5 2. exd5 Qxd5 3. Nc3 Qa5 4. d4 Nf6 5. Nf3`. White's third move develops a knight while attacking the queen on d5. Black relocates the queen, and the later position has two White knights and one Black knight developed from their starting squares. Black's queen has moved twice. These are observable facts about the sequence; they are not a verdict that Black's opening is unsound.

The queen's retreat may also achieve something, such as choosing a useful diagonal. Calling every queen move a wasted tempo ignores its function. Conversely, a developing move that does not address an immediate threat can be a blunder despite looking healthy in a development count. Compare what each side has achieved and what remains vulnerable. The phrase with tempo is most informative when the annotator names the threat, the relevant replies, and the resulting improvement.

An attack on a queen is not a check. The defender may capture the attacker, create a stronger threat, interpose, or choose a counterattack instead of moving the queen. Even when retreat is sensible, several squares may be available. Our opening example records the reply actually selected, not a proof that the queen had to choose a5. The distinction follows the same adversarial principle used for checking sequences, though the legal response set is usually much larger.

There is no fixed conversion rate between a tempo and a pawn. In an open position, one move may bring a rook to a decisive file; in a blocked position, several maneuvers may be needed before any threat exists. A useful practical question is specific: if I accept this pawn, which additional move does the opponent obtain, and what can that move accomplish? Answering with a concrete target is more reliable than reciting that three tempi are worth a pawn.

## 4.7 Initiative and compensation need an object

The initiative is the practical capacity to pose threats that influence the opponent's choices. It is not merely being the player who attacks something. A threat that can be ignored without cost may have little force; an apparently quiet move can seize the initiative by creating a threat that is difficult to meet. Likewise, compensation for sacrificed material must consist of identifiable benefits: accessible king lines, active pieces, recoverable targets, advancing pawns, or some combination of these.

Distinguish temporary compensation from lasting resources. A lead in development can disappear if the opponent consolidates. A protected passed pawn may remain a long-term concern. An exposed king may be in immediate danger or may become safe after the queens are exchanged. Before sacrificing, specify what must happen before the defender completes a freeing move. This gives the calculation a deadline and makes the proposed compensation testable rather than merely optimistic.

A sacrifice can be sound for different reasons. It may force mate, recover greater material, reach a demonstrable draw, or produce a position judged sufficient by deeper analysis. These reasons require different evidence. A forced mating certificate supports a narrower and stronger assertion than an impression of attacking chances. If only the played continuation has been checked, say so. Admiration for a beautiful game does not license replacing its untested alternatives with imagined inevitability.

## 4.8 Historical laboratory: four different uses of time

<!-- DIAGRAM_START POS-0047 -->

**POS-0047 — Immortal Game: before the final forcing checks. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | · | ♝ | · | ♚ | · | ♞ | ♜ |
| 7 | ♟ | · | · | ♟ | · | ♟ | ♟ | ♟ |
| 6 | ♞ | · | · | ♗ | · | · | · | · |
| 5 | · | ♟ | · | ♘ | ♙ | ♘ | · | ♙ |
| 4 | · | · | · | · | · | · | ♙ | · |
| 3 | · | · | · | ♙ | · | ♕ | · | · |
| 2 | ♙ | · | ♙ | · | ♔ | · | · | · |
| 1 | ♛ | · | · | · | · | · | ♝ | · |

White: Ke2, Qf3, Bd6, Nd5, Nf5, Pa2, Pc2, Pd3, Pg4, Pe5, Ph5. Black: Ke8, Qa1, Ra8, Rh8, Bg1, Bc8, Na6, Ng8, Pb5, Pa7, Pd7, Pf7, Pg7, Ph7.

```fen
r1b1k1nr/p2p1ppp/n2B4/1p1NPN1P/6P1/3P1Q2/P1P1K3/q5b1 w kq - 2 21
```

<!-- DIAGRAM_END POS-0047 -->

**EXAMPLE-0047 — GAME-0007.** In the conventional score of Anderssen–Kieseritzky, London, 1851, White's rooks are gone while several Black pieces remain on their original squares. The exact day and some venue traditions are disputed; we do not supply a fictitious precise date. From this diagram White has a bounded mating strategy: `21. Nxg7+ Kd8 22. Qf6+`. Black has two legal replies at this point. After `22...Nxf6`, `23. Be7#` mates; after `22...Ne7`, `23. Qxe7#` mates. [SRC-0012; SRC-0013]

The queen sacrifice in the played branch draws the g8-knight to f6, where it no longer defends e7. The bishop can then move from d6 to e7 and deliver mate. The other branch requires a different final move, not blind repetition of the remembered finish. Black's inventory cannot rescue a king whose available defenses all fail within this verified tree. This proves the final combination from the displayed position. It does not prove that every earlier sacrifice was necessary or optimal, and the chapter makes no such claim.

<!-- DIAGRAM_START POS-0048 -->

**POS-0048 — Evergreen Game: before twenty Rxe7. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | ♜ | · | · | ♚ | · | ♜ | · |
| 7 | ♟ | ♝ | ♟ | ♟ | ♞ | ♟ | · | ♟ |
| 6 | · | ♝ | ♞ | · | · | ♙ | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | ♕ | · | · | · | · | · | · | · |
| 3 | ♗ | · | ♙ | ♗ | · | ♛ | · | · |
| 2 | ♙ | · | · | · | · | ♙ | ♙ | ♙ |
| 1 | · | · | · | ♖ | ♖ | · | ♔ | · |

White: Kg1, Qa4, Rd1, Re1, Ba3, Bd3, Pa2, Pf2, Pg2, Ph2, Pc3, Pf6. Black: Ke8, Qf3, Rb8, Rg8, Bb6, Bb7, Nc6, Ne7, Pa7, Pc7, Pd7, Pf7, Ph7.

```fen
1r2k1r1/pbppnp1p/1bn2P2/8/Q7/B1PB1q2/P4PPP/3RR1K1 w - - 0 20
```

<!-- DIAGRAM_END POS-0048 -->

**EXAMPLE-0048 — GAME-0008.** Anderssen–Dufresne, conventionally called the Evergreen Game, is securely associated with 1852 in the consulted historical discussion; the customary Berlin venue is not established by the early sources inspected there. The conventional continuation is `20. Rxe7+ Nxe7 21. Qxd7+ Kxd7 22. Bf5+ Ke8 23. Bd7+ Kf8 24. Bxe7#`. Its educational value is the cooperation of rook, queen, bishops and advanced pawn. [SRC-0013; SRC-0014]

Read that line as a played-score illustration. Legal alternatives exist, so it is not presented as a complete proof of forced mate from the diagram against every defense. The checking moves recruit successive units: the rook draws a knight, the queen draws the king, and the bishops then control the king's route. Instead of concluding that sacrificed material never matters, identify which lines become available after each removal. A beautiful finish demonstrates the power of coordinated activity within the branch that actually occurred.

<!-- DIAGRAM_START POS-0049 -->

**POS-0049 — Kibbey-Dorman: before the last forcing checks. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | ♞ | · | ♛ | · | ♜ | · | · |
| 7 | ♟ | ♝ | ♟ | ♟ | · | · | ♟ | · |
| 6 | · | ♟ | · | · | ♟ | ♘ | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | ♙ | · | ♙ | ♘ | · |
| 3 | · | · | · | ♗ | · | · | ♙ | ♚ |
| 2 | ♙ | ♙ | ♙ | · | · | · | · | ♙ |
| 1 | ♖ | · | · | · | ♔ | · | · | ♖ |

White: Ke1, Ra1, Rh1, Bd3, Ng4, Nf6, Pa2, Pb2, Pc2, Ph2, Pg3, Pd4, Pf4. Black: Kh3, Qd8, Ra8, Rf8, Bb7, Nb8, Pb6, Pe6, Pa7, Pc7, Pd7, Pg7.

```fen
rn1q1r2/pbpp2p1/1p2pN2/8/3P1PN1/3B2Pk/PPP4P/R3K2R w KQ - 1 16
```

<!-- DIAGRAM_END POS-0049 -->

**EXAMPLE-0049 — GAME-0009.** The reported Kibbey–Dorman miniature provides a compact ending with White's queen already absent. From the diagram `16. Bf1+` has exactly one legal reply, `16...Bg2`; then `17. Nf2#` ends the game. The bishop first activates a long checking diagonal, compelling an obstruction; the knight then gives a check that the defending bishop cannot neutralize. Every defensive branch at this short endpoint is accounted for. [SRC-0008]

The consulted historian reproduces a report published in Chess Review in August–September 1942. That publication date does not establish the playing date or venue, which remain unknown in our metadata. Nor does the verified endpoint establish the objective soundness of the preceding queen sacrifice. The example is useful precisely because we can separate a complete local mating argument from a historically reported whole game and from an unperformed evaluation of all its earlier choices.

<!-- DIAGRAM_START POS-0050 -->

**POS-0050 — Reported Karpov-Buzan game before sixteen Rxc6. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | · | · | ♜ | · | · | ♚ | · |
| 7 | ♟ | · | · | ♛ | ♝ | ♟ | ♟ | · |
| 6 | · | ♟ | ♞ | ♟ | · | · | · | ♟ |
| 5 | · | · | · | ♘ | · | · | · | · |
| 4 | · | · | · | · | ♞ | ♗ | · | · |
| 3 | ♙ | · | · | · | · | ♘ | · | · |
| 2 | · | ♙ | · | · | · | ♙ | ♙ | ♙ |
| 1 | · | · | ♖ | ♕ | · | ♖ | ♔ | · |

White: Kg1, Qd1, Rc1, Rf1, Bf4, Nf3, Nd5, Pb2, Pf2, Pg2, Ph2, Pa3. Black: Kg8, Qd7, Ra8, Rd8, Be7, Ne4, Nc6, Pb6, Pd6, Ph6, Pa7, Pf7, Pg7.

```fen
r2r2k1/p2qbpp1/1pnp3p/3N4/4nB2/P4N2/1P3PPP/2RQ1RK1 w - - 0 16
```

<!-- DIAGRAM_END POS-0050 -->

**EXAMPLE-0050 — GAME-0010.** In the reported Karpov–Buzan game, London, 1995, White played `16. Rxc6`, taking the knight, and Black resigned in the published score. An instructive response to examine is `16...Qxc6 17. Nxe7+`: the knight captures a bishop with check and attacks the queen on c6. Black can choose among legal king moves, but cannot use that turn simply to rescue the queen while leaving the check unanswered. [SRC-0012]

This explains a tactical objection to the apparently natural recapture. It does not establish that the queen recapture was forced, nor prove the entire position's optimal evaluation. The historical witness is indirect: Winter quotes a later newspaper report, not an original scoresheet inspected for this project. The fragment nonetheless offers a clear practical habit. Before assuming an offered rook can be taken profitably, check whether the recapture gives the opponent a forcing move against a more valuable target.

## 4.9 A practical order of inspection

Use material counting after checking the urgent facts, rather than as a reason to skip them. First identify checks, immediate mating threats and exposed kings. Next note pieces that can be captured or attacked with force. Then calculate the candidate's forcing replies far enough to know what remains. Only after that compare the resulting inventory, activity, pawn features and continuing threats. This is a flexible inspection order, not a demand to enumerate every legal move on every turn.

When two reasonable moves remain, describe the tradeoff in words before compressing it into an evaluation. One move may preserve a pawn but leave a rook inactive; another may return the pawn to activate both rooks. A third may exchange queens and remove an attack entirely. Naming the benefits and costs reveals what further calculation is needed. Saying that a move feels active often conceals the missing step: active against which target, on what move, and with what reply available?

Be especially careful when counting at the end of your imagined line. The opponent moves after your last capture unless the game has ended. Ask whose turn it is, which pieces changed their protective duties, and whether a new check intervenes before the expected recapture. The corner-knight example ended with bare kings because the accounting continued one move farther. The poisoned-pawn example ended with mate because the reply was examined before celebrating the extra pawn.

This procedure also improves postgame analysis. Record the first incorrect assumption, not merely the final losing move. Perhaps the material count was wrong; perhaps a legal escape was overlooked; perhaps a development slogan was used where a forcing defense was required. Different errors call for different practice. Repeated inventory mistakes suggest slower board updates, while repeated poisoned captures suggest deliberate inspection of the opponent's checks and back-rank access.

## 4.9.1 Separate a lasting feature from a temporary opportunity

Some advantages persist until the structure changes; others exist only while the opponent lacks a convenient move. An extra pawn remains an inventory fact unless it is returned or captured. A lead in development can evaporate when the opponent completes development. Neither fact alone determines which side should hurry. The extra-pawn side may need immediate action to prevent its capture, while an active side may need a preparatory move before attacking effectively.

A useful planning sentence has a condition and a deadline: this rook can enter if the file stays open, or this knight can reach the target before the defender arrives. Such sentences expose the opponent's possible interruption. They also distinguish an observation from a prediction. The rook's open file is visible now; its eventual penetration still depends on entry-square control. The knight's route is geometrically available; its safety on arrival still requires calculation. Precision about these stages makes strategic language accountable to moves.

## 4.10 Study and transfer

Work through the exercises without guessing a numerical evaluation for positions whose outcome has not been established. Some tasks ask for a count, others for a legal refutation, and others for a statement of evidentiary limits. Learning to distinguish these requests is part of learning chess. A correct answer to a narrow question should remain narrow until additional analysis supports a broader conclusion.

For transfer, take a position from your own game immediately before a capture you considered. Write the material change, the opponent's forcing replies, and the task of the moved piece. Then reconstruct the position after the strongest reply you can find. Compare the surviving inventory with your original expectation. This exercise connects the bookkeeping of this chapter to the reproducible notation of Chapter 3 and prepares the tactical relationships of Chapter 5.

Material tells us what resources remain; mobility tells us where they may act; time tells us which possibilities can become effective before the opponent intervenes. Their values emerge through interaction. The next chapter follows individual attack and defense relations closely enough to show how a legal move can change several of them at once. Keep the teaching scale, but require the board to justify the conclusion.

<!-- PROSE_END -->

## Exercises

Foundation tasks establish counts; application tasks require concrete lines; diagnostic tasks require appropriately limited conclusions. Complete solutions: [Exercise solutions](#exercise-solutions).

### PUZZLE-0053 — Foundation

Count each side in POS-0038 under the elementary scale. What does equality establish?

### PUZZLE-0054 — Foundation

After Bxe6 fxe6 in POS-0039, give the relative material change and the remaining inventory.

### PUZZLE-0055 — Foundation

Why does the king have no exchange price in this teaching scale?

### PUZZLE-0056 — Application

Refute Qxb7 in POS-0040 and account for the king defenses.

### PUZZLE-0057 — Application

What precise claim does Qxb7 Re1+ Kf2 establish in POS-0041?

### PUZZLE-0058 — Application

Show how h3 changes the immediate back-rank mechanism in POS-0040. What remains unproved?

### PUZZLE-0059 — Foundation

List every legal destination of the c1-bishop in POS-0042, and compare the initial position.

### PUZZLE-0060 — Foundation

List the d4-knight destinations in POS-0043. Does the count prove a winning position?

### PUZZLE-0061 — Foundation

List the a1-knight destinations in POS-0044 and state a conditional centralization principle.

### PUZZLE-0062 — Application

Explain Nb3+ Kc4 Nxd4 Kxd4 in POS-0045. What was gained, and where should accounting stop?

### PUZZLE-0063 — Application

In the sequence leading to POS-0046, identify development facts and a move that develops with an attack.

### PUZZLE-0064 — Diagnostic

Why is attacking a queen different from checking a king when evaluating a tempo gain?

### PUZZLE-0065 — Diagnostic

Do three pawns always compensate for a knight or bishop? Give the variables a useful comparison must inspect.

### PUZZLE-0066 — Challenge

Give a complete short mating strategy from POS-0047, including both replies to Qf6+.

### PUZZLE-0067 — Diagnostic

What is verified about the Evergreen continuation, and what stronger assertion is deliberately withheld?

### PUZZLE-0068 — Application

Finish POS-0049 and distinguish the source publication date from the playing date.

### PUZZLE-0069 — Application

After Rxc6 Qxc6 in POS-0050, find the forcing move and the additional target. Is the queen recapture forced?

### PUZZLE-0070 — Transfer

Design an analysis note for a capture in your own game that keeps material, activity and urgency separate.


## Sources and verification

Source references: SRC-0001 (rules); SRC-0011 (Shannon, §§3–4); SRC-0012/0013 (Immortal score and historical qualification; reported Karpov fragment); SRC-0013/0014 (Evergreen score and context); SRC-0008 (Kibbey–Dorman report). Full bibliographic records and consultation dates are in the project bibliography. Original exposition and analytical comments are the author's.

All displayed positions, positive lines and concrete registered claims undergo legal replay or enumeration. The final Immortal and Kibbey mating strategies are checked against every legal defensive branch. Evergreen is a played-line illustration; the Karpov recapture line is conditional. No engine or tablebase was run. Nonterminal strategic assessments remain authorial interpretations, not engine-verified evaluations. See the [Chapter evidence ledger](#chapter-evidence-ledger).


---

## Exercise solutions

Author explanations. Legal lines are registered; conceptual transfer tasks include completion criteria. No engine evaluations.

## PUZZLE-0053

Each side has eight pawns, a knight, a bishop, two rooks and a queen: eight plus three plus three plus ten plus nine equals thirty-three. This establishes an equal weighted inventory, not equal activity or an objectively drawn position. If your answer supplies a winner from the sum alone, you have promoted an estimate beyond its evidence.

## PUZZLE-0054

White gives a bishop valued at three and takes a rook valued at five, improving the relative ledger by two. The surviving White rook faces a Black pawn, totals five against one. Initially the totals were eight against six, so the lead rises from two to four. Counting the recapturing pawn as another loss is double counting: it survives on e6.

## PUZZLE-0055

The king cannot be legally captured or exchanged, and leaving it attacked is forbidden. Checkmate decides the game independently of material totals. Its lack of an exchange price does not mean it has no useful activity, especially in endings. A very large artificial computer weight can be a programming device; it is not a legal permission to trade the king.

## PUZZLE-0056

After Qxb7, Black has Re1#. The rook checks along the first rank. The White pawns occupy f2, g2 and h2; f1 and h1 are attacked by the rook, and the king cannot capture e1 from g1. The queen cannot capture the rook or interpose on f1. A correct material gain on b7 therefore loses to a terminal reply.

## PUZZLE-0057

The line is legal because f2 is vacant and is not attacked by the rook on e1 or Black remaining forces. It refutes the claim that the same rook move is immediate mate. It does not establish that the queen capture is best or that White can force a win. The diagnostic error would be replacing one overbroad conclusion with its opposite.

## PUZZLE-0058

The legal illustration h3 Re1+ Kh2 supplies a flight square on h2. Black no longer has the identical immediate mate in that branch. Nothing here proves h3 uniquely best or evaluates every alternative Black move. Creating a flight square can have costs, so a general demand to advance a king pawn before every capture would exceed the example.

## PUZZLE-0059

The bishop can move to d2, e3, f4, g5 or capture on h6: five choices. In the initial position its d2-pawn blocks that diagonal and its b2-pawn blocks the other, giving zero legal bishop moves. White has not yet developed the bishop; the d-pawn move has made development possible. Confusing a cleared route with an already moved piece leads to inaccurate development counts.

## PUZZLE-0060

The eight destinations are b3, b5, c2, c6, e2, e6, f3 and f5. They are all legal in the registered position. Eight is a count of available moves, not a proof of a forced result. To discuss activity, additionally identify useful tasks and targets rather than treating all destinations as equally valuable.

## PUZZLE-0061

Only b3 and c2 are available. The edge removes destinations that a central knight could have, which supports a general preference for central influence. The preference remains conditional on safety, stable access and the task. A corner knight can still have a useful forcing move in another position, as the next task demonstrates.

## PUZZLE-0062

Nb3+ forks the king on c5 and rook on d4. In the displayed legal branch White takes the rook, but Black then takes the knight. Only kings remain, a dead position. White has exchanged a knight for a rook rather than captured a free rook. Continue the ledger through the recapture; the shown king reply is an illustration, not an assertion of uniqueness.

## PUZZLE-0063

Nc3 develops the b1-knight while attacking the queen on d5. After the full sequence, White has knights on c3 and f3 while Black has a knight on f6; Black queen has moved to d5 and then a5. Those facts do not refute the opening. The retreat can serve a purpose, and the selected reply to a queen attack is not forced by the rules.

## PUZZLE-0064

A king check must be answered so the king is no longer attacked. A queen attack can sometimes be ignored in favor of a stronger check, mating threat, capture or counterattack. Even a sensible queen retreat may have several destinations and improve its placement. State which response matters instead of assuming that every attack buys an identical unit of useful time.

## PUZZLE-0065

No. The scale gives equal approximate inventory, but pawn location, connection, advance, promotion prospects and king safety affect their work. The minor piece needs accessible targets and useful squares. Also inspect whose turn it is and whether immediate threats prevent the pawns from acting. These are comparison variables, not a claim that either side always benefits from the exchange.

## PUZZLE-0066

White plays Nxg7+, and Black has only Kd8. After Qf6+ the complete reply set is Nxf6 and Ne7. Against Nxf6, Be7# mates; against Ne7, Qxe7# mates. The saved certificate enumerates every legal defensive branch from this diagram. Omitting Ne7 leaves the argument incomplete, even if the familiar played finish is correct.

## PUZZLE-0067

Every move in Rxe7+ Nxe7 Qxd7+ Kxd7 Bf5+ Ke8 Bd7+ Kf8 Bxe7# is legal and its endpoint is mate. The conventional score and qualified historical context are sourced. The project has not refuted every alternative defense from the starting diagram, so it does not certify that the entire sequence is a forced best-play mate. Legal replay and historical occurrence are distinct from exhaustive evaluation.

## PUZZLE-0068

Bf1+ has exactly one legal reply, Bg2. White then plays Nf2#, giving a complete short mating argument. The consulted historian reports publication in Chess Review in August-September 1942. That does not establish when or where the game was played. Recording 1942 as an exact playing date would manufacture metadata rather than resolve it.

## PUZZLE-0069

Nxe7+ captures the bishop with check and attacks the queen on c6. Black must answer the check; the three legal king replies are Kh8, Kf8 and Kh7, and Nxc6 is legal afterward in each branch. The queen recapture is an illustrative acceptance, not a forced defense. The reported score ends at Rxc6 with resignation, not with this analysis played out.

## PUZZLE-0070

A complete note identifies the starting position and side to move, the material taken and possibly lost, the moved piece task, and the opponent forcing replies. Reconstruct the final board before counting the surviving inventory. State what has been verified and what remains an assessment. Without a supplied personal game there is no unique move answer; the required output is a reproducible note with these components, not an invented game.


---

## Chapter evidence ledger

Run 003 · 10 November 2026. Author self-review; independent review pending.

| Claim | Registry evidence | Classification / boundary |
|---|---|---|
| Elementary piece weights and equal inventories | POS-0038/0039; material_totals tests | Teaching convention, not exact chess evaluation. Shannon SRC-0011 contextualizes approximate evaluation. |
| Poisoned capture and single-feature counterexample | POS-0040/0041 legal lines; terminal tests | Immediate mate proved; legal escape refutes that mate only. No best-move claim. |
| Bishop and knight legal mobility | POS-0001/0042/0043/0044; piece_legal_count tests | Exact counts for White to move. Useful activity remains task-dependent. |
| Corner-knight fork and recapture | POS-0045; terminal insufficient-material test | Shown branch ends bare kings; initial king reply not uniquely forced. |
| Tempo and development counts | POS-0046 full initial replay | Observable placements and move count; no opening verdict or fixed pawn/tempo conversion. |
| Immortal final mate | POS-0047 supplied strategy, both final defenses | Exhaustive defensive certificate within five plies; does not certify earlier sacrifices. |
| Evergreen fragment | POS-0048; full factual score GAME-0008 | Legal conventional played finish and terminal mate; no exhaustive best-play claim. |
| Kibbey final mate | POS-0049; only Bg2 after Bf1+ | Exhaustive defensive certificate within three plies; playing date unknown. |
| Karpov conditional queen recapture | POS-0050; three king replies after Nxe7+ | Queen capture after each verified; Qxc6 not forced; historical score ends at resignation. |

13 diagrams, 13 example records, 18 original exercises with explanatory keys, four primary factual game records. All nonterminal strategic assessments are authorial interpretations or general heuristics; not engine-checked. Source provenance and exact-date uncertainties remain in SOURCES.md and OPEN_ISSUES.md.

Machine outcomes and current counts: counts.json and check_results.json. Draft completion is not publication certification.


## Bibliographic records used

1. FIDE. *Laws of Chess taking effect from 1 January 2023*. Approved 7 August 2022. English authentic text. https://handbook.fide.com/chapter/E012023. Accessed 10 November 2026. [SRC-0001]

8. Winter, Edward. “Chaos in a Miniature.” *Chess Notes*. https://www.chesshistory.com/winter/extra/laskerthomas.html. Accessed 10 November 2026. [SRC-0008]

11. Shannon, Claude E. “Programming a Computer for Playing Chess.” Philosophical Magazine 41(314), March 1950, 256–275. Computer History Museum scan: https://d1yx3ys82bpsa0.cloudfront.net/chess/programming-a-computer-for-playing-chess.shannon.062303002.pdf ; catalog https://www.computerhistory.org/chess/doc-431614f453dde/ . §§3–4 inspected; PDF-page locators in source register. [SRC-0011]

12. Winter, Edward. “The Immortal Game (Anderssen v Kieseritzky).” Chess Notes. https://www.chesshistory.com/winter/extra/immortal.html . Includes indirect Karpov–Buzan newspaper witness. [SRC-0012]

13. Devon Junior Chess Association. “Adolf Anderssen.” https://www.devonjuniorchess.co.uk/content/adolf-anderssen . Embedded two historical PGN mainlines; source's commentary and disputed context not imported. [SRC-0013]

14. Winter, Edward. “The Evergreen Game (Anderssen v Dufresne).” Chess Notes. https://www.chesshistory.com/winter/extra/evergreen.html . Venue uncertainty retained. [SRC-0014]

Consulted 10 November 2026. Full source limitations are retained in the project source register and evidence ledger.


## Referenced prerequisite positions

### POS-0001 — Initial position

White to move. White at the bottom.

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | ♞ | ♝ | ♛ | ♚ | ♝ | ♞ | ♜ |
| 7 | ♟ | ♟ | ♟ | ♟ | ♟ | ♟ | ♟ | ♟ |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | ♙ | ♙ | ♙ | ♙ | ♙ | ♙ | ♙ | ♙ |
| 1 | ♖ | ♘ | ♗ | ♕ | ♔ | ♗ | ♘ | ♖ |

```fen
rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1
```

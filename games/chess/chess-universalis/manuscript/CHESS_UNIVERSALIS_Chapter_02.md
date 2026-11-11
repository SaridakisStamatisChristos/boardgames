# Chapter 2 — Check, Mate, and the Geometry of Escape

**Chapter identifier:** CH-01-02  
**Prerequisite:** CH-01-01.  
**Learning objectives:** Enumerate legal check evasions; construct and challenge a mating proof; distinguish a forced mating line from a cooperative line; distinguish stalemate, a dead position, and a merely defended draw.  
**Notation:** SAN and FEN retain Chapter 1's conventions. A mating move carries `#`; a checking move without an established immediate mate carries `+`. Diagrams are shown from White's side. Solutions are supplied separately.

<!-- PROSE_START -->

## 2.1 From recognizing a pattern to establishing a result

Recognizing a familiar mating shape is an efficient way to generate an idea. It is not sufficient to establish that the idea works. A rook on the last rank, a queen beside the king, or two pieces converging on an exposed monarch may suggest mate, but an overlooked capture or flight square can reverse the conclusion. This chapter develops the reasoning that turns a visual impression into a defensible result.

Chapter 1 established the legal framework. We will now use it to ask a more demanding question: have all the opponent's legal resources been accounted for? The objective is neither to memorize every mating pattern nor to calculate long variations at once. It is to make short arguments complete. A complete argument about two moves is more useful than a dramatic six-move story that assumes the defender cooperates.

A mating proof has two layers. First, the checking move must be legal in the actual position, including the attack on the moving side's own king. Second, the defender must have no legal response. In a forced sequence, the second layer repeats after every defensive turn. Whenever the defender has several legal alternatives, an argument that considers only one leaves an open branch. The existence of another branch does not automatically refute the attack, but it creates a duty to examine it.

We will use small constructed arrangements to isolate mechanisms and three sourced historical fragments to combine them. Constructed positions are labeled as such; their purpose is controlled comparison. Historical examples are not exempt from checking, and a legal continuation supplied by an analyst must not silently become part of the historical score. The difference between what happened and what could have happened is as important here as the difference between check and checkmate.

## 2.2 Building an escape-square map

Start with the king's neighboring squares. On an edge there are fewer than eight, and in a corner fewer still. For each square, ask whether it is occupied by a friendly unit, occupied by an enemy that can legally be captured, or empty. Then determine whether the king would be attacked after moving there. The phrase after moving is essential: the departing king and any captured unit can change sliding-piece lines.

A useful escape-square map records the reason a destination fails. One square may be occupied by a friendly pawn; another controlled by a bishop; a third attacked by the checking rook itself. These are different constraints. Removing the bishop will not free the pawn's square, while advancing the pawn might create a flight square without removing a single attacking piece. Good attacking and defensive decisions begin by identifying the actual source of confinement.

<!-- DIAGRAM_START POS-0013 -->

**POS-0013 — Back-rank net before Re8 mate. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | · | · | ♚ | · |
| 7 | · | · | · | · | · | ♟ | ♟ | ♟ |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | · |
| 1 | · | · | · | · | ♖ | · | ♔ | · |

White: Kg1, Re1. Black: Kg8, Pf7, Pg7, Ph7.

```fen
6k1/5ppp/8/8/8/8/8/4R1K1 w - - 0 1
```

<!-- DIAGRAM_END POS-0013 -->

**EXAMPLE-0013.** White can play `1. Re8#`. From g8, Black's on-board neighboring squares are f8, h8, f7, g7, and h7. The rook controls f8 and h8, while Black's own pawns occupy the three seventh-rank squares. The checking rook on e8 cannot be captured by the king two files away, there is no Black piece to capture it, and Black has no unit that can interpose on f8. Every response category is closed.

This is a back-rank mate, but naming it adds nothing to the proof unless the geometry has been inspected. The pawns that ordinarily shelter the king now obstruct its escape. That does not make pawn shelter a bad principle. It shows that shelter and mobility are separate features whose relative importance depends on the opponent's access. Later attacking chapters will study how to create access; our immediate task is to verify the result once it exists.

<!-- DIAGRAM_START POS-0014 -->

**POS-0014 — A flight square changes the result. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | · | · | ♚ | · |
| 7 | · | · | · | · | · | ♟ | · | ♟ |
| 6 | · | · | · | · | · | · | ♟ | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | · |
| 1 | · | · | · | · | ♖ | · | ♔ | · |

White: Kg1, Re1. Black: Kg8, Pg6, Pf7, Ph7.

```fen
6k1/5p1p/6p1/8/8/8/8/4R1K1 w - - 0 1
```

<!-- DIAGRAM_END POS-0014 -->

**EXAMPLE-0014.** One changed pawn location alters the answer. Here Black's g-pawn stands on g6, leaving g7 empty. After `1. Re8+`, Black has the legal reply `1...Kg7`. The rook still dominates the eighth rank, but it does not control g7. The printed plus sign therefore expresses a different outcome from the hash sign in the preceding example. The reply set after the check contains exactly this king move.

This square is often called a flight square, and creating such space is commonly described as making luft. The comparison does not prove that moving a particular pawn is always the right defense in a real game. A pawn advance can weaken diagonals or create other threats. What it proves is the local mechanism: an escape square changes this immediate mate into a check with a reply. Positional prescriptions should remain no broader than the supporting analysis.

## 2.3 Why king captures require a new board

An apparently unprotected checking piece invites a king capture. The first inspection must ask what disappears when that piece is removed. A unit can hide a rook or bishop behind it; taking the front unit may reveal an attack on the capturer's destination. The relevant attack map is the map of the resulting position, not a frozen picture of the starting board.

<!-- DIAGRAM_START POS-0015 -->

**POS-0015 — Capturing the front rook would expose a rear rook. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♚ | · | · | · | ♜ | · | · | · |
| 7 | · | · | · | · | · | · | · | · |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | ♜ | · | · | · |
| 4 | · | · | · | · | ♔ | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | · |
| 1 | · | · | · | · | · | · | · | · |

White: Ke4. Black: Ka8, Re5, Re8.

```fen
k3r3/8/8/4r3/4K3/8/8/8 w - - 0 1
```

<!-- DIAGRAM_END POS-0015 -->

**EXAMPLE-0015.** The rook on e5 checks White's king on e4, while a second Black rook stands on e8. The proposed king capture from e4 to e5 is illegal: removing the front rook opens the e-file from the rear rook to e5. The checking unit's immediate removal does not make the destination safe. White instead has four legal replies: `Kf4`, `Kd4`, `Kf3`, and `Kd3`. The registered illustrative continuation is `1. Kf3`; it is not presented as a strategically optimal choice among equivalent-looking king moves.

Notice how a disciplined proof differs from a defender count. You might say that the e5-rook is defended by the e8-rook, which is correct. Yet the board-update explanation tells you why the defense persists after capture. In complicated positions, shorthand such as defended can become unreliable if the defender is obstructed or a different capture opens another line. Reconstructing the resulting board prevents a useful label from replacing calculation.

The same discipline applies when the king moves away without capturing. Its old square can have been blocking a line toward the intended destination. Conversely, a capture may remove the sole attacker of that destination. This is why a diagram shaded with current attacks can aid learning but cannot replace legal-move testing. Attacks are relationships among the current pieces, and a king move changes those relationships.

## 2.4 Capturing, interposing, and escaping

The three familiar response mechanisms are a search classification, not three guaranteed options. A particular check may allow several captures, several blocks, and several king moves, or none of one kind. The task is to enumerate what is legal before evaluating which response is preferable. Searching only king moves can miss an uncomplicated capture that makes an impressive attacking idea collapse.

<!-- DIAGRAM_START POS-0016 -->

**POS-0016 — Three different mechanisms answer a rook check. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | ♜ | · | · | ♚ |
| 7 | · | · | · | · | · | · | · | · |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | ♗ | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | · |
| 1 | · | · | · | · | ♔ | ♗ | · | · |

White: Ke1, Bf1, Bb5. Black: Kh8, Re8.

```fen
4r2k/8/8/1B6/8/8/8/4KB2 w - - 0 1
```

<!-- DIAGRAM_END POS-0016 -->

**EXAMPLE-0016.** White is checked along the e-file. The complete legal reply set is `Kf2`, `Kd2`, `Kd1`, `Bxe8`, `Bbe2`, and `Bfe2`. The bishop on b5 can capture the checking rook on e8. Either bishop can interpose on e2; the extra letter in `Bbe2` or `Bfe2` identifies the bishop's starting file. Chapter 3 develops this notation systematically. Three king moves also escape the line. Thus all three response mechanisms are genuinely available in one small position.

An annotation need not print every quiet legal move in every ordinary position. A claim of checkmate, however, is a universal claim about the defender's reply set, so omitting a legal evasion invalidates that claim. The practical search can be selective when choosing promising moves; the final assertion of mate cannot be selective about whether a reply exists. This distinction connects elementary mating proofs to the broader discipline of calculation.

<!-- DIAGRAM_START POS-0017 -->

**POS-0017 — A knight check can be captured, not blocked. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | · | · | · | ♚ |
| 7 | · | · | · | · | · | · | · | · |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | ♞ | · | · |
| 2 | · | · | · | · | · | · | ♙ | · |
| 1 | · | · | · | · | ♔ | · | · | · |

White: Ke1, Pg2. Black: Kh8, Nf3.

```fen
7k/8/8/8/8/5n2/6P1/4K3 w - - 0 1
```

<!-- DIAGRAM_END POS-0017 -->

**EXAMPLE-0017.** Black's knight on f3 checks the White king on e1. White can capture it with `1. gxf3`, and four king replies are also legal: `Kf2`, `Ke2`, `Kf1`, and `Kd1`. There is no interposition square because a knight does not attack along a traversable line. This does not make the check automatically decisive. It simply removes one category from the response search.

Be especially wary of describing a knight check as unblockable and then treating unblockable as synonymous with unavoidable. The first word concerns a mechanism; the second concerns an outcome. A checking knight can be captured or escaped. The example is deliberately elementary because the same linguistic error appears in much more advanced analysis, where an impressive characteristic of a threat is mistaken for proof of success.

## 2.5 A pinned defender and the king's special restriction

Chapter 1 introduced the rule that a pinned piece can still attack a square for king-safety purposes. Here we make that rule concrete. A king cannot exploit an enemy piece's inability to move by stepping onto a square that piece attacks. The legal definition of attack includes this case. [SRC-0001, Arts. 3.1.3 and 3.9]

<!-- DIAGRAM_START POS-0018 -->

**POS-0018 — A pinned knight still prevents a king capture. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | ♚ | · | · | · |
| 7 | · | · | · | · | ♞ | · | · | · |
| 6 | · | · | ♟ | · | · | · | · | · |
| 5 | · | · | ♔ | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | · |
| 1 | · | · | · | · | ♖ | · | · | · |

White: Kc5, Re1. Black: Ke8, Ne7, Pc6.

```fen
4k3/4n3/2p5/2K5/8/8/8/4R3 w - - 0 1
```

<!-- DIAGRAM_END POS-0018 -->

**EXAMPLE-0018.** White's rook on e1 pins the Black knight on e7 against the king on e8. The knight nevertheless attacks c6. White's king on c5 therefore cannot capture Black's pawn on c6. The proposed king capture is illegal even though moving the knight away from the e-file would expose Black's king. White can instead play `1. Kd6`, among other legal choices, but no evaluation of that continuation is needed to establish the forbidden capture.

Compare this with a non-king capture of a piece protected by an absolutely pinned unit. In some circumstances that capture is legal and the pinned defender cannot recapture. The king's case must not be generalized from the non-king case. The difference is not an arbitrary exception invented for a puzzle; it follows from the specific attack definition governing king safety. A strong learner notices when the identity of the capturing piece changes the applicable reasoning.

This is a useful point to revise your internal vocabulary. Attacked, defended, movable, capturable, and safe are related but distinct descriptions. A piece may attack a square without having a legal move to it. A piece may be capturable by one unit but not by the king. A king's neighboring square may be empty yet unavailable. Precise language is a practical aid to calculation because it prevents one relationship from being substituted for another.

## 2.6 Double check and a complete branching proof

A discovered check occurs when a moving piece uncovers another piece's attack on the king. If the moving piece also attacks the king, the result is double check. A legal double check requires a king move in response: capturing or interposing against only one checker leaves the other attack. Its force comes from simultaneous obligations, not from an extra rule awarding victory to the attacker.

The game between Richard Réti and Savielly Tartakower, Vienna 1910, supplies a compact example. Its historical treatment requires care. The early score witnesses discussed by Edward Winter stop after White's tenth move with resignation. The familiar mating finish is therefore preserved here as analysis, not silently appended as played moves. The exact playing day is not assigned. [SRC-0006]

<!-- DIAGRAM_START POS-0019 -->

**POS-0019 — Reti-Tartakower before the queen sacrifice. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | ♞ | ♝ | · | ♚ | ♝ | · | ♜ |
| 7 | ♟ | ♟ | · | · | · | ♟ | ♟ | ♟ |
| 6 | · | · | ♟ | · | · | · | · | · |
| 5 | · | · | · | · | ♛ | · | · | · |
| 4 | · | · | · | · | ♞ | · | · | · |
| 3 | · | · | · | ♕ | · | · | · | · |
| 2 | ♙ | ♙ | ♙ | ♗ | · | ♙ | ♙ | ♙ |
| 1 | · | · | ♔ | ♖ | · | ♗ | ♘ | ♖ |

White: Kc1, Qd3, Rd1, Rh1, Bf1, Bd2, Ng1, Pa2, Pb2, Pc2, Pf2, Pg2, Ph2. Black: Ke8, Qe5, Ra8, Rh8, Bc8, Bf8, Ne4, Nb8, Pc6, Pa7, Pb7, Pf7, Pg7, Ph7.

```fen
rnb1kb1r/pp3ppp/2p5/4q3/4n3/3Q4/PPPB1PPP/2KR1BNR w kq - 0 9
```

<!-- DIAGRAM_END POS-0019 -->

**GAME-0002 / EXAMPLE-0019.** The registered historical sequence has reached the position after Black's eighth move. White's queen is on d3, bishop on d2, rook on d1, and king on c1. The queen and bishop currently obstruct the rook's file. White begins:

```pgn
[SetUp "1"]
[FEN "rnb1kb1r/pp3ppp/2p5/4q3/4n3/3Q4/PPPB1PPP/2KR1BNR w kq - 0 9"]

9. Qd8+ Kxd8 10. Bg5+ *
```

The queen's move gives check at close range. Black has only the legal reply of taking it with the king. Then the bishop leaves d2 for g5. This attacks d8 along the diagonal through f6 and e7 and simultaneously opens the rook's file from d1. Black is checked by both bishop and rook. Blocking the rook with the queen, for example, would leave the bishop's check unanswered; capturing the bishop would leave the rook's check.

<!-- DIAGRAM_START POS-0020 -->

**POS-0020 — Reti-Tartakower at the reported resignation. Black to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | ♞ | ♝ | ♚ | · | ♝ | · | ♜ |
| 7 | ♟ | ♟ | · | · | · | ♟ | ♟ | ♟ |
| 6 | · | · | ♟ | · | · | · | · | · |
| 5 | · | · | · | · | ♛ | · | ♗ | · |
| 4 | · | · | · | · | ♞ | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | ♙ | ♙ | ♙ | · | · | ♙ | ♙ | ♙ |
| 1 | · | · | ♔ | ♖ | · | ♗ | ♘ | ♖ |

White: Kc1, Rd1, Rh1, Bf1, Bg5, Ng1, Pa2, Pb2, Pc2, Pf2, Pg2, Ph2. Black: Kd8, Qe5, Ra8, Rh8, Bc8, Bf8, Ne4, Nb8, Pc6, Pa7, Pb7, Pf7, Pg7, Ph7.

```fen
rnbk1b1r/pp3ppp/2p5/4q1B1/4n3/8/PPP2PPP/2KR1BNR b - - 1 10
```

<!-- DIAGRAM_END POS-0020 -->

Black has exactly two legal responses, `10...Ke8` and `10...Kc7`. The first allows `11. Rd8#`; the second allows `11. Bd8#`. The project stores and checks both branches. After the king retreats to e8, the rook arrives on d8 with protection from the bishop on g5, which also controls e7. After the king goes to c7, the bishop returns from g5 to d8, gives check along d8–c7, and is protected by the rook on d1.

Examine the second mate more closely. From c7 the Black king's neighboring squares are b8, c8, d8, b7, d7, b6, c6, and d6. Its own knight, bishop, and pawns occupy b8, c8, b7, and c6. The bishop checks c7 in the actual position; moving the king from c7 to b6 would uncover the bishop's attack on b6. The rook on d1 controls d6 and d7 and protects the bishop on d8. Capturing that bishop is illegal because the rook protects it. The adjacent diagonal check cannot be blocked. A mate claim that ignored the king's retreat squares would remain incomplete despite recognizing the famous combination.

The forced-mate argument has now accounted for every defensive choice after the queen check. It establishes that this move initiates a mate within three White moves under the stated position. It does not establish that the move is the unique winning choice, that every preceding move was best, or that the analytical mating moves were historically played. Those are separate claims requiring separate evidence.

## 2.7 Removing a resource: Morphy's final two moves

A mating attack can succeed by forcing a defender away from an important square. Paul Morphy's consultation game against the Duke of Brunswick and Count Isouard, Paris 1858, provides a short final sequence. The exact day and opera-performance details remain disputed in the historical literature, so they are not fixed in our metadata. The factual score is preserved, while only the relevant finish is analyzed here. [SRC-0007]

<!-- DIAGRAM_START POS-0021 -->

**POS-0021 — Morphy before the final queen sacrifice. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | ♚ | ♝ | · | ♜ |
| 7 | ♟ | · | · | ♞ | · | ♟ | ♟ | ♟ |
| 6 | · | · | · | · | ♛ | · | · | · |
| 5 | · | · | · | · | ♟ | · | ♗ | · |
| 4 | · | · | · | · | ♙ | · | · | · |
| 3 | · | ♕ | · | · | · | · | · | · |
| 2 | ♙ | ♙ | ♙ | · | · | ♙ | ♙ | ♙ |
| 1 | · | · | ♔ | ♖ | · | · | · | · |

White: Kc1, Qb3, Rd1, Bg5, Pa2, Pb2, Pc2, Pf2, Pg2, Ph2, Pe4. Black: Ke8, Qe6, Rh8, Bf8, Nd7, Pe5, Pa7, Pf7, Pg7, Ph7.

```fen
4kb1r/p2n1ppp/4q3/4p1B1/4P3/1Q6/PPP2PPP/2KR4 w k - 0 16
```

<!-- DIAGRAM_END POS-0021 -->

**GAME-0003 / EXAMPLE-0020.** White plays `16. Qb8+`. Black's only legal reply is `16...Nxb8`. The knight leaves d7, where it obstructed White's rook on the d-file, and captures the queen on b8. White then plays `17. Rd8#`. The sequence contains a sacrifice, but its elementary logic is resource removal: a forced reply clears the rook's route.

Why can the Black king on e8 not take the rook on d8? White's bishop on g5 protects d8 along f6 and e7. The bishop also controls e7. The king's f7-square contains a friendly pawn, f8 a friendly bishop, and d7 is controlled by the rook on d8. Black's remaining queen and rook cannot capture the checking rook or interpose between adjacent d8 and e8. The final mate depends on the rook and bishop together.

The attack illustrates the difference between total material and relevant material. Black still has several pieces, but their locations do not provide a legal reply. White's two active attacking units perform precisely the necessary jobs. We should not infer that material counting is useless or that development always compensates for a queen. We can infer that a concrete terminal result takes precedence over an abstract count.

The forcing claim is narrow and reproducible. All legal replies after the queen check are enumerated, and the resulting rook move is checked for mate. We do not need to copy a nineteenth-century commentator's praise or invent an engine score to explain the finish. Historical fame may draw attention to the example; the proof rests on the board.

## 2.8 A mating move need not be made by the checking piece

A king move is normally associated with escape or improved activity. It can also uncover a distant rook's attack. This is an especially clear way to see that the moving unit and the checking unit need not be the same. The king does not attack another king across the board; it changes a line belonging to another piece.

Edward Lasker's game against George Thomas, London 1912, is famous for a king hunt, but the opening move order varies among published scores. We retain an explicitly identified early-source ordering reported in Winter's source comparison. The position of the final combination is unaffected by the relevant transpositions. The database record does not pretend that this ordering is beyond archival dispute. [SRC-0008]

<!-- DIAGRAM_START POS-0022 -->

**POS-0022 — Lasker-Thomas before the discovered mating move. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | ♞ | · | · | · | ♜ | · | · |
| 7 | ♟ | ♝ | ♟ | ♟ | ♛ | · | ♟ | · |
| 6 | · | ♟ | · | · | ♟ | ♘ | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | ♙ | · | · | ♘ | ♙ |
| 3 | · | · | · | · | · | · | ♙ | · |
| 2 | ♙ | ♙ | ♙ | · | ♗ | ♙ | · | ♖ |
| 1 | ♖ | · | · | · | ♔ | · | ♚ | · |

White: Ke1, Ra1, Rh2, Be2, Ng4, Nf6, Pa2, Pb2, Pc2, Pf2, Pg3, Pd4, Ph4. Black: Kg1, Qe7, Ra8, Rf8, Bb7, Nb8, Pb6, Pe6, Pa7, Pc7, Pd7, Pg7.

```fen
rn3r2/pbppq1p1/1p2pN2/8/3P2NP/6P1/PPP1BP1R/R3K1k1 w Q - 5 18
```

<!-- DIAGRAM_END POS-0022 -->

**GAME-0004 / EXAMPLE-0021.** After Black's seventeenth move, White can play the historical finish `18. Kd2#`. The king leaves e1, opening the first rank from the rook on a1 to the Black king on g1. White's rook on h2 controls g2 and h1, and the knight on g4 controls f2 and h2. The newly opened rook controls f1 as well as giving check on g1. Capturing or blocking the checking line is unavailable to Black's remaining units.

There is also a legal analytical alternative, `18. O-O-O#`. Castling likewise clears e1 and brings the rook to d1, opening a first-rank check toward g1. The castling conditions hold in the registered position. This does not make castling the historical finish: the score ends with the king move. The alternative is useful as a counterexample to the assumption that a mate-in-one problem must have a unique solution.

The example therefore teaches two forms of restraint. Do not identify a checker by looking only at the piece that moved, and do not identify a historical move by looking only at an attractive legal alternative. Geometry determines which piece gives check; source evidence determines which move belongs in the score. An annotation can discuss both without confusing them.

## 2.9 A mating net is more than an attack map

A mating net is a useful descriptive term for coordinated restrictions that leave the king unable to meet a decisive check. It does not imply that every covered square is permanently controlled. A capture can remove a defender; an interposition can break a line; an enemy pawn can become a blocker for its own king. A net is a relationship that must survive the actual defensive reply.

The constructed rook examples isolate one component, flight-square availability. The historical examples combine several components: an obstructing piece is displaced, a line opens, a checking unit is protected, and friendly defenders become obstacles. Comparing these functions is more useful than learning the examples as unrelated tricks. Ask which unit covers the escape, which unit supplies the check, and which response has been removed.

This functional view also improves defense. When facing an attack, search for a way to change one necessary relationship. If the mate needs a protected rook, can its protector be exchanged or distracted? If it needs confinement, can a safe flight square be created? If it needs an open line, can a piece interpose with a threat? These are candidate-generating questions rather than guarantees that such a defense exists.

A failed mate claim can be instructive even when the attack remains strong. In POS-0014, the flight square refutes immediate mate; it does not establish that Black has an objectively good position. A single legal evasion disproves the terminal claim, whereas a broader evaluation requires examining what follows. Distinguishing these levels of conclusion prevents correction of one exaggeration from creating another.

## 2.10 Stalemate, dead positions, and the scope of possibility

Stalemate concerns the present turn: the side to move has no legal move and is not in check. A dead position concerns all possible legal continuations: neither side can ever give mate. A theoretical draw normally concerns what happens under adequate defense. The quantifiers differ. No move now, no possible mate ever, and no forced win against correct defense are three different propositions.

<!-- DIAGRAM_START POS-0023 -->

**POS-0023 — Two knights can appear in a legal mating position. Black to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♚ | · | · | · | · | · | · | · |
| 7 | · | · | ♘ | · | · | · | · | · |
| 6 | · | ♔ | ♘ | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | · |
| 1 | · | · | · | · | · | · | · | · |

White: Kb6, Nc6, Nc7. Black: Ka8.

```fen
k7/2N5/1KN5/8/8/8/8/8 b - - 0 1
```

<!-- DIAGRAM_END POS-0023 -->

**EXAMPLE-0022.** Black's king on a8 is checkmated by White's king on b6 and knights on c6 and c7. The c7-knight checks a8, the c6-knight controls a7 and b8, and the White king controls b7. This legal mating arrangement is enough to refute the claim that two knights against a bare king can never produce checkmate. No assertion about forcing this position from an arbitrary ending is needed.

The point is logical rather than a request to learn an endgame immediately. To disprove an absolute impossibility claim, one legal instance suffices. To show that a player can force a result, one must address resistance. The difference between possible and forced is central both to endgame theory and to the definition of a dead position. Material labels must be attached to the correct kind of conclusion.

<!-- DIAGRAM_START POS-0024 -->

**POS-0024 — King and bishop against a bare king. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | · | · | ♚ | · |
| 7 | · | · | · | · | · | · | · | · |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | ♗ | · | · | · | · | · |
| 1 | · | ♔ | · | · | · | · | · | · |

White: Kb1, Bc2. Black: Kg8.

```fen
6k1/8/8/8/8/8/2B5/1K6 w - - 0 1
```

<!-- DIAGRAM_END POS-0024 -->

**EXAMPLE-0023.** King and bishop against a bare king is different. Neither side can give mate through legal play. The bare king cannot legally attack the opposing king, and king plus one bishop cannot construct a mating position against a bare king. The project independently checks the latter finite geometric assertion by enumerating distinct-square placements with nonadjacent kings, retaining structurally legal positions with the bare king to move, and looking for checkmate. No mating arrangement exists in that material class; capturing the bishop only reduces it to bare kings.

This bounded enumeration is a material-specific proof aid, not a tablebase probe and not a general dead-position detector. It does not classify arbitrary blocked-pawn positions or answer every insufficient-material question. Its assumptions and tested placement count are saved in the verification output. The example shows how an exact claim can be supported without borrowing certainty from an unrelated tool.

Dead positions also need not be stalemates. In POS-0024, ordinary king and bishop moves are available, yet the game is already drawn by the dead-position rule. Conversely, a stalemate with queens or rooks does not imply that the same material could never give mate in another arrangement. The legal state of this position and the possible outcomes of a material class are different objects of analysis.

## 2.11 Turning proof into a practical habit

At the board, you cannot write a long legal-move certificate after every check. You can cultivate a short routine that approximates the same discipline. Locate the checker, identify all available king destinations, and examine captures and interpositions. For a forcing sequence, repeat the routine at each defensive turn. A familiar pattern can accelerate the search, but an unfamiliar legal reply must be examined on its merits.

When solving the following exercises, separate generating a candidate from certifying it. First propose the move or result. Then try to refute your own answer by finding a capture, block, flight square, or changed line. Finally state the narrowest conclusion established. If you found a mating continuation against one defense only, say so until the other defenses have been checked. This is a practice of analytical precision, not hesitation for its own sake.

The next chapter makes the record of these arguments more reliable. A legal proof can still be damaged by an ambiguous move, incorrect side-to-move field, or variation attached to the wrong branch. CH-01-03 teaches the notation and reconstruction tools that preserve both the geometry and the evidentiary distinctions developed here. The goal is a reader who can reproduce the argument rather than merely trust its author.

<!-- PROSE_END -->

## 2.12 Exercises

Work from the registered diagrams. Explain rejected alternatives, not just the selected move. Solutions: [Exercise solutions](#exercise-solutions).

**PUZZLE-0019.** In POS-0013, give the mating move and classify each neighboring square of Black's king as attacked or occupied by a friendly piece.

**PUZZLE-0020.** In POS-0014, give the complete legal reply set after `1. Re8+`. Which single structural change explains the difference from POS-0013?

**PUZZLE-0021.** In POS-0015, explain why the king cannot capture the front rook. List all legal king replies.

**PUZZLE-0022.** In POS-0016, find one capture, one interposition, and one king move that answer check. Then list all six legal replies.

**PUZZLE-0023.** In POS-0016, why must the two bishop moves to e2 be distinguished in the score? State the correct SAN for each.

**PUZZLE-0024.** In POS-0017, find a pawn reply to check and explain why no interposition can answer the knight.

**PUZZLE-0025.** In POS-0018, assess the proposed White king capture on c6. Why does the e-file pin not authorize it?

**PUZZLE-0026.** Starting from POS-0019, reconstruct the three historical plies ending with the double check. Identify both checking pieces and the lines they use.

**PUZZLE-0027.** In POS-0020, list every legal reply and a mating answer to each. Explain why one branch alone would not prove the combination.

**PUZZLE-0028.** Prove the mate after the analytical continuation `10...Kc7 11. Bd8#`. Account for all eight neighboring squares and the possibility of capture or interposition.

**PUZZLE-0029.** In POS-0021, find the forcing queen move, the only legal reply, and the mating continuation. Which obstruction disappears?

**PUZZLE-0030.** In the final Morphy position, explain the separate jobs of the White rook and bishop. Why does Black's extra material not provide a legal reply?

**PUZZLE-0031.** In POS-0022, find the historical mate and name the checking piece. Why does the fact that White moved the king not imply a king-to-king check?

**PUZZLE-0032.** In POS-0022, find the alternative castling mate. Explain why a solver's correct alternative must remain separate from the historical mainline.

**PUZZLE-0033.** In POS-0023, prove checkmate and explain precisely which impossibility claim this position refutes.

**PUZZLE-0034.** In POS-0024, distinguish having legal moves from having a possible mating continuation. What limited claim does the material enumeration establish?

**PUZZLE-0035.** Distinguish a stalemate, a dead position, and a theoretically defended draw in terms of whose moves or possible continuations must be considered. Use one example from this chapter and one from Chapter 1.

**PUZZLE-0036.** An annotation shows one mating line but omits another legal defensive move. State what is proved, what remains unproved, and how to repair the analysis without guessing the result.

## Sources and evidence notes

SRC-0001 retains the FIDE rules baseline from Chapter 1, checked again on 10 November 2026; relevant provisions are Arts. 3.1.3, 3.9 and 5.1–5.2. The new historical sources are Edward Winter's “Réti v Tartakower, Vienna, 1910” (SRC-0006), “Morphy v the Duke and Count” (SRC-0007), and “Chaos in a Miniature” (SRC-0008), at https://www.chesshistory.com/winter/extra/retitartakower.html, https://www.chesshistory.com/winter/extra/morphy.html, and https://www.chesshistory.com/winter/extra/laskerthomas.html respectively. Accessed 10 November 2026. Original witnesses described by Winter are indirect citations unless a reproduced original has actually been inspected; their page references are not presented as independently verified pinpoints here.

Rules claims are rules-based; terminal claims use full legal-reply enumeration; forced combinations use saved complete defensive trees; history is sourced with explicit uncertainties; the proof routine is authorial pedagogy. No engine evaluation, tablebase distance, unique-best-move claim, or unrecorded historical intention is asserted. See [Chapter evidence ledger](#chapter-evidence-ledger).


---

## Exercise solutions

All eighteen solutions belong to the exercise key and are excluded from narrative word counts. A correct result requires a reason that survives the opponent's legal resources.

## PUZZLE-0019

`1. Re8#`. The Black king's f8 and h8 squares are attacked by the rook; f7, g7 and h7 contain Black pawns. The rook cannot be captured or its adjacent checking line to the king blocked by any Black unit. Naming a back-rank pattern without explaining these constraints is incomplete.

## PUZZLE-0020

`1...Kg7` is the only legal reply after `1. Re8+`. Black's g-pawn has moved to g6, freeing g7. The rook still controls the eighth rank, so the difference is the seventh-rank flight square, not a reduction of rook range. This refutes immediate mate, not every possible later attack.

## PUZZLE-0021

The capture e4–e5 removes the front rook but places White's king on the e8-rook's open file. It is illegal. The legal moves are `Kf4`, `Kd4`, `Kf3`, and `Kd3`. If you included d5 or f5, remember that the front rook on e5 attacks along its rank before any such king move.

## PUZZLE-0022

Examples are `Bxe8` (capture), `Bfe2` (interposition), and `Kd1` (escape). The full set is `Kf2`, `Kd2`, `Kd1`, `Bxe8`, `Bbe2`, `Bfe2`. Either bishop can block on e2. The exercise tests complete classification, not whether a preferred defensive style is better.

## PUZZLE-0023

`Bbe2` is the move from b5, and `Bfe2` the move from f1. Both bishops can legally reach e2, so `Be2` is ambiguous. The starting-file letters resolve the ambiguity. Do not infer a source square merely from which bishop seems more natural to move.

## PUZZLE-0024

`1. gxf3` captures the checking knight. A knight's attack has no intervening squares on which a piece can block it. King moves also exist, so the check is neither mate nor an unavoidable loss of the king. If you treated unblockable as decisive, separate a restriction on defenses from the absence of all defenses.

## PUZZLE-0025

White cannot move the king c5–c6 to capture the pawn: the pinned knight on e7 still attacks c6 for king-safety purposes. The e-file pin prevents some knight moves but does not remove that attack. The king must respect this definition even if a non-king capturer could exploit the pin in another position.

## PUZZLE-0026

`9. Qd8+ Kxd8 10. Bg5+`. The bishop on g5 checks along f6–e7–d8. The rook on d1 checks up the newly cleared d-file. The queen's departure and capture and the bishop's departure both matter to opening the file. Update all three plies before examining replies.

## PUZZLE-0027

Black can play only `10...Ke8` or `10...Kc7`. White answers `11. Rd8#` or `11. Bd8#` respectively. The complete defensive reply set is checked. One branch would show a successful response to one defense, leaving the other branch unproved; it would not establish a forced mate.

## PUZZLE-0028

After `11. Bd8#`, Black's king is on c7. Friendly pieces occupy b8 (knight), c8 (bishop), b7 (pawn), and c6 (pawn). Moving the king away from c7 toward b6 would open the bishop's diagonal onto b6; the rook on d1 controls d6 and d7 and protects d8. Thus all eight destinations fail. The king cannot capture the protected bishop, no other Black unit can capture it, and there is no square between d8 and c7 for an interposition.

## PUZZLE-0029

`16. Qb8+ Nxb8 17. Rd8#`. The Black knight leaves d7 to make the only legal reply to the queen's check. Its departure clears the White rook's route from d1 to d8. The result is checked through every defensive branch, rather than inferred from a spectacular sacrifice.

## PUZZLE-0030

The rook checks the e8-king from d8 and controls d7. The bishop on g5 protects the rook and controls e7. Black's own bishop on f8 and pawn on f7 obstruct those escape squares. No Black piece can capture the checker or block the adjacent checking line. Total material does not help when none of it supplies a legal evasion.

## PUZZLE-0031

`18. Kd2#` clears e1 and uncovers Ra1's first-rank attack on Kg1. The checking piece is the rook, not White's king. Rh2 controls g2 and h1, Ng4 controls f2 and h2, and the checking rook controls f1. The kings do not stand adjacent or attack each other.

## PUZZLE-0032

`18. O-O-O#` is also legal and mate. It clears e1 and places the a1-rook on d1 with an open first-rank line to g1. The historical record used here ends with `18. Kd2#`, so the castling move belongs in an explicitly analytical variation. Correct chess analysis alone cannot determine what was actually played.

## PUZZLE-0033

Nc7 checks Ka8. Nc6 controls a7 and b8, and Kb6 controls b7. The king has no capture, escape or other legal reply. The example refutes “two knights against a bare king can never give mate.” It does not prove that mate can be forced from any arbitrary two-knight ending.

## PUZZLE-0034

The side to move has legal moves, but neither army can ever mate in this material class. The bounded enumeration searches all retained distinct-square king–king–bishop placements with the bare king to move and finds no mating configuration. It supports this material-specific impossibility claim; it does not solve arbitrary dead-position detection or provide a tablebase distance.

## PUZZLE-0035

Stalemate concerns the present position: the side to move lacks a legal move and is not in check; Chapter 1 POS-0010 is an example. A dead position rules out every possible legal mating continuation by either side; Chapter 2 POS-0024 has legal moves but is dead. A theoretically defended draw concerns the result against adequate resistance; a legal mate might still occur after a blunder. Do not replace a possibility statement with a statement about best defense.

## PUZZLE-0036

The supplied line proves at most that mate follows against the shown defense. The omitted legal move is an unresolved branch, not automatic evidence that the attack fails. Return to its exact position, verify that reply's legality, and either supply a sound continuation against it or narrow/correct the original claim. Record uncertainty until the branch is resolved.

## Diagnostic use

For each exercise, award one practice point for the conclusion and one for a complete governing reason. This 36-point rubric is an authorial study aid, not a validated test or rating predictor. Review escape maps after mistakes in 19–21, response classification after 22–25, branch completeness after 26–30, and claim scope after 31–36. Retest with changed piece locations or a different defensive branch; immediate answer repetition is not evidence of transfer.


---

## Chapter evidence ledger

Run 002 · 10 November 2026. Author self-review; independent review pending.

| Claim | Items | Evidence | Scope |
|---|---|---|---|
| Back-rank mate versus flight-square escape | POS-0013/0014; EXAMPLE-0013/0014 | Legal reply enumeration after Re8 | Immediate result only; no universal pawn-move prescription. |
| King capture opens a rear rook | POS-0015 | Illegal e4–e5 capture rejected; complete legal reply set tested | Resulting attack map rather than initial occupancy. |
| Three response mechanisms and knight-check limitation | POS-0016/0017 | Exact six- and five-move reply sets checked | All relevant legal evasions enumerated. |
| Pinned knight still forbids king capture | POS-0018 | SRC-0001 Art. 3.1.3; c5–c6 illegal | King-safety attack definition; not a claim about every non-king capture. |
| Réti–Tartakower source endpoint | GAME-0002 | SRC-0006, Winter's comparison of early score witnesses | Played mainline ends 10.Bg5+ with resignation. Underlying originals are indirect citations here. |
| Réti forced mating continuation | POS-0019/0020; EXAMPLE-0019 | Complete supplied-strategy tree, all Black legal replies | After Qd8+, Kxd8 is forced; after Bg5+, both Ke8 and Kc7 are covered. No unique-best or prior-opening evaluation. |
| Morphy finish | GAME-0003; POS-0021 | SRC-0007 score; full defensive tree | Qb8+ forces Nxb8; Rd8 is mate. Date/day/opera uncertainty preserved. |
| Lasker historical finish and alternate mate | GAME-0004; POS-0022 | SRC-0008; both terminal outcomes checked | Kd2 is played finish; castling is analysis. Selected early-source ordering explicitly qualified. |
| Two knights can form mate | POS-0023 | Static legal-move enumeration | Refutes absolute impossibility, not a forced win against arbitrary defense. |
| K+B vs K has no mating arrangement | POS-0024 | Actual enumeration of 223,944 distinct-square, nonadjacent-king placements; zero checkmates | Saved result and reproducible script; material-specific static proof aid, not tablebase or general dead-position detector. |

Every new FEN passes structural validity checks, and every positive sequence and alternative is legally replayed. Constructed positions are not claimed to have a fully proved path from the standard initial arrangement. Source commentary has not been copied. No engine score or tablebase result is used. Numbered position/sequence checks are not interchangeable with historical verification; the source and chess dimensions remain separate.


## Referenced prerequisite positions

### POS-0010 — Black is stalemated

Black to move. White at the bottom.

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | · | · | · | ♚ |
| 7 | · | · | · | · | · | ♔ | · | · |
| 6 | · | · | · | · | · | · | ♕ | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | · |
| 1 | · | · | · | · | · | · | · | · |

```fen
7k/5K2/6Q1/8/8/8/8/8 b - - 0 1
```

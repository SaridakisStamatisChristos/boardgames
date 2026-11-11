# Chapter 5 — The First Tactical Relationships

**Chapter identifier:** CH-01-05  
**Prerequisite:** CH-01-04.  
**Learning objectives:** Map attacks and usable defenses; distinguish threats from existing attacks; identify forks, pins, skewers and discovered lines; inspect the opponent's resources; verify net gain rather than a motif's appearance. This chapter introduces relationships; Part III develops their systematic combinations.

<!-- PROSE_START -->

## 5.1 From pieces to relationships

A board inventory names objects. Tactical understanding begins when we add relationships: a bishop attacks a knight, a pawn protects a square, a rook blocks a queen's line, or a king's position prevents a recapture. The same pieces can produce entirely different possibilities after one move. What changes may be less conspicuous than the moved unit itself: an abandoned diagonal, a newly opened file, or a defender that now has another urgent responsibility.

Chapter 4 treated material as a conditional estimate. This chapter supplies a language for some of the conditions. A knight can attack a queen while checking a king; a pawn can appear to defend a square yet be unable to capture legally; a rook can stand behind an intervening bishop and become active when that bishop moves. These are concrete relations, not additional movement rules. The legal foundations remain those of Chapter 1.

A tactical motif is a recognizable arrangement of relations. It helps generate a candidate move, but it does not certify the candidate. Seeing a fork tells us which two targets a knight attacks. It does not yet tell us whether the knight can be captured or whether either target can escape with a stronger threat. We therefore pair each motif with a question about the defender's resources and a requirement to update the whole board.

## 5.2 Attack, defense and threat are different statements

An attack concerns a piece's present movement geometry toward a square, with intervening occupancy taken into account. For sliding pieces, the first occupied square ends the ray. Knights jump; pawns attack diagonally rather than along their forward movement. A defended piece has friendly support in some relevant sense, but the word requires care: geometric support does not necessarily provide a legal recapture in the line being considered.

King safety makes that distinction essential. Under the rules, an enemy piece can attack a square even when moving that piece would expose its own king. This matters when deciding where a king may move. For a proposed exchange, however, the question is whether the defender can legally make the required recapture after the preceding move. Keep an attack map and a legal move test as related but different tools. [SRC-0001, Articles 3.1.3 and 3.9]

A threat concerns a future possibility that matters if the opponent does not respond adequately. It can involve mate, material, promotion or another substantial improvement. An attack on a piece is not automatically a serious threat to win it: the piece may be sufficiently protected, able to move with check, or tactically immune. Conversely, a move can threaten mate without attacking any currently occupied square. Describe the proposed future action rather than relying on the word threat alone.

<!-- DIAGRAM_START POS-0051 -->

**POS-0051 — An undefended bishop and an opposing rook check. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | ♜ | · | ♚ | · |
| 7 | · | · | · | · | · | · | ♟ | ♟ |
| 6 | ♝ | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | ♘ | · | · |
| 2 | · | · | · | · | · | · | ♙ | ♙ |
| 1 | ♖ | · | · | · | · | · | ♔ | · |

White: Kg1, Ra1, Nf3, Pg2, Ph2. Black: Kg8, Re8, Ba6, Pg7, Ph7.

```fen
4r1k1/6pp/b7/8/8/5N2/6PP/R5K1 w - - 0 1
```

<!-- DIAGRAM_END POS-0051 -->

**EXAMPLE-0051.** Black's bishop on a6 is attacked by White's rook and has no immediate geometric defender. White can play `Rxa6`. Before celebrating, inspect Black's forcing replies: `...Re1+` is available. In this particular position White can answer `Nxe1`, capturing the rook with the f3-knight. The mere existence of a check does not refute the capture. Its consequences must be followed, just as the original capture's consequences must be followed.

This example resists two shortcuts. Taking an undefended piece without checking replies can lose a game, as Chapter 4 showed. Refusing every capture because the opponent has some check can also miss a sound opportunity. An adequate decision distinguishes a dangerous check from one that can be answered profitably. Here the rook on a6 need not return to defend the king; a different White unit performs that task. This is a first instance of cooperation across separate parts of the board.

## 5.3 Count usable defenders, not just arrows

<!-- DIAGRAM_START POS-0052 -->

**POS-0052 — A defended knight whose king cannot recapture. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | ♚ | · | · | · |
| 7 | · | · | · | · | ♞ | · | · | · |
| 6 | · | · | ♘ | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | · |
| 1 | · | · | · | · | ♖ | · | ♔ | · |

White: Kg1, Re1, Nc6. Black: Ke8, Ne7.

```fen
4k3/4n3/2N5/8/8/8/8/4R1K1 w - - 0 1
```

<!-- DIAGRAM_END POS-0052 -->

**EXAMPLE-0052.** Black's knight on e7 stands next to its king on e8. White's knight on c6 can play `Nxe7`. Black's apparent king recapture would expose the king on the e-file to White's rook on e1. Thus `...Kxe7` is illegal. The king's adjacency alone does not make the knight safely defended against this capture. Nor does the rook need to move to affect the outcome: its existing line determines the king's available choices.

Counting attackers and defenders is useful when the captures form a simple sequence with no intervening resources. Even then, the values and order matter. A queen attacking a pawn protected by another pawn cannot assume that one attacker versus one defender is an equal trade. A low-value attacker and a high-value recapturer may create a different transaction from the reverse arrangement. Counting bodies without tracking their values discards precisely the information needed to assess the exchange.

The position also changes after each capture. Removing the front piece may reveal another defender behind it; moving a pawn may open a bishop; capturing toward the king may expose a rook check. Before each expected recapture, rebuild the relevant lines from the resulting board. The exercise is not to memorize a large collection of arrows in the starting diagram. It is to notice which arrows persist, disappear or appear after the first move.

A loose piece is one whose protection or mobility makes it vulnerable to tactical pressure. An undefended piece is an obvious candidate, but a defended piece can also be loose if the defender is pinned, overloaded or subject to removal. Use the term as a warning to investigate, rather than as a prediction that material must fall. Sometimes a loose-looking piece is bait for an immediate mating combination; sometimes it is simply an oversight.

## 5.4 A fork: one unit, more than one target

<!-- DIAGRAM_START POS-0054 -->

**POS-0054 — A knight check also attacks the queen. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | · | ♚ | · | · |
| 7 | · | · | ♛ | · | · | · | · | · |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | ♘ | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | ♙ |
| 1 | · | · | · | · | · | · | ♔ | · |

White: Kg1, Nd4, Ph2. Black: Kf8, Qc7.

```fen
5k2/2q5/8/8/3N4/8/7P/6K1 w - - 0 1
```

<!-- DIAGRAM_END POS-0054 -->

**EXAMPLE-0054.** White's knight can play `Ne6+`, checking the king on f8 and attacking the queen on c7. The knight's two attacks arise from its geometry on e6. Black has four legal king replies: to g8, e8, f7 or e7. After each, the knight can capture the queen on c7. For example, `Ne6+ Ke8 Nxc7+` is a legal line. The check sign after the final capture depends on the king's chosen destination.

The first check imposes urgency. Black cannot spend the reply moving the queen while leaving the king in check. This makes a king-and-queen fork particularly forceful, provided the checking unit cannot be removed and the king has no capturing reply that also solves the attack. Here the complete reply set can be enumerated. We establish the available queen capture after each reply, without claiming an exact final game outcome for every resulting ending.

<!-- DIAGRAM_START POS-0055 -->

**POS-0055 — A pawn can capture the attempted forking knight. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | · | ♚ | · | · |
| 7 | · | · | ♛ | ♟ | · | · | · | · |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | ♘ | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | ♙ |
| 1 | · | · | · | · | · | · | ♔ | · |

White: Kg1, Nd4, Ph2. Black: Kf8, Qc7, Pd7.

```fen
5k2/2qp4/8/8/3N4/8/7P/6K1 w - - 0 1
```

<!-- DIAGRAM_END POS-0055 -->

**EXAMPLE-0055.** Add a Black pawn on d7. Now `Ne6+ dxe6` is legal. The pawn captures the forking knight, answering the check and removing the attack on the queen in the same move. The diagram still contains the visual pattern of king and queen at knight-fork distance. What has changed is the defender's access to the landing square. A pattern can identify a candidate while the first legal reply defeats its purpose.

When considering a fork, inspect the destination before the targets. Can the forking unit be captured? Does moving it expose your own king? Is one target protected so that taking it merely trades equal or greater value? Does either target have a forcing move that changes the sequence? These questions keep recognition connected to calculation. In a real game the most important feature may be the pawn that can remove the knight, rather than either spectacular target.

Forks are not confined to knights. A pawn may attack two units on adjacent diagonals, a bishop may attack along two diagonal directions, and a queen can combine several lines. The essential relation is one attacking unit against multiple relevant objects or threats. The knight is an especially convenient teaching case because its jump makes the landing square easy to isolate, while the opponent's inability to interpose against its check sharply limits the replies.

## 5.5 Pins: constrained movement and its limits

A pin aligns an attacking sliding piece, an intervening enemy unit, and a more consequential object behind that unit. If moving the intervening unit would expose its own king to attack, the constraint is absolute for those moves: they are illegal. If the rear object is a queen or another valuable piece, the pin is relative. Moving may lose material, but it remains legal unless some separate king-safety problem prevents it.

<!-- DIAGRAM_START POS-0053 -->

**POS-0053 — A relative pin permits a legal knight move. Black to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | ♛ | · | ♚ | · |
| 7 | · | · | · | · | · | · | · | · |
| 6 | · | · | ♞ | · | · | · | · | · |
| 5 | · | ♗ | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | · |
| 1 | · | · | · | · | · | · | ♔ | · |

White: Kg1, Bb5. Black: Kg8, Qe8, Nc6.

```fen
4q1k1/8/2n5/1B6/8/8/8/6K1 b - - 0 1
```

<!-- DIAGRAM_END POS-0053 -->

**EXAMPLE-0053.** White's bishop on b5 looks through Black's knight on c6 toward the queen on e8. Black can legally play `Nd4`; White can then play `Bxe8`, taking the queen. The knight is relatively pinned. Calling its move illegal would confuse a tactical cost with a rule. A stronger move elsewhere could conceivably justify abandoning a queen in another position, so even the strategic prohibition must remain conditional.

The absolutely constrained knight in EXAMPLE-0052 illustrates a different relation: after White's capture, Black's king cannot recapture onto the rook's file. Similar geometry may forbid a pawn or minor piece from leaving a file, rank or diagonal. The exact prohibited move matters. A pinned piece can sometimes move along the pin line while maintaining the obstruction, or capture the pinning piece. The label pinned does not automatically mean immobilized in every direction.

Another frequent mistake is to assume that a pinned enemy unit no longer attacks squares. King-move legality retains the rules' broader attack definition. Thus a king cannot treat a square as safe simply because its enemy protector would be unable to make a legal move elsewhere. For ordinary recapture analysis, by contrast, test the actual move and the resulting exposure. Using the same informal word defend for both situations can conceal this distinction, so explanations should name the relevant king-safety test.

A pin can be created by moving the attacker, by moving a rear target onto a line, or by clearing intervening material. It can disappear when the king moves, when a blocker interposes, when the attacker is exchanged, or when the target behind the pinned unit no longer matters. Tactical relations are events in a changing position. Recognizing how one ends is as useful as recognizing how to create it.

## 5.6 Skewers and what the later capture is worth

<!-- DIAGRAM_START POS-0057 -->

**POS-0057 — A skewer still requires a net-material calculation. Black to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | ♛ | · | · | · | · | · | · |
| 7 | · | ♚ | · | · | · | · | · | · |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | ♙ |
| 1 | · | ♖ | · | · | · | · | ♔ | · |

White: Kg1, Rb1, Ph2. Black: Kb7, Qb8.

```fen
1q6/1k6/8/8/8/8/7P/1R4K1 b - - 0 1
```

<!-- DIAGRAM_END POS-0057 -->

**EXAMPLE-0057.** Black is in check from White's rook on b1. The king on b7 stands in front of its queen on b8. A legal continuation is `Kc8 Rxb8+ Kxb8`. White captures the queen, but the rook is recaptured. The relative material transaction is queen for rook, a four-unit improvement under our teaching scale. Calling it the gain of a free queen would stop the accounting too early.

A skewer attacks a front object and exposes a rear one when the front object moves. It is often taught as a reversed pin, which is a useful geometric comparison. The tactical distinction concerns the defender's response: in a pin, moving the front unit is constrained by what lies behind; in a skewer, the front unit is induced or required to move, allowing access to the rear target. King checks make the latter relation particularly clear.

Even here, identify actual replies. The displayed continuation is an illustration, not a declaration that Black must choose c8. After a different legal king move, the queen capture may have a different check suffix or recapture possibility. The motif does not choose a branch for the defender. Part III will examine how skewers combine with checks, blocked routes and overloaded defenses to produce stronger forcing arguments.

## 5.7 Discovering a line and updating both sides

<!-- DIAGRAM_START POS-0056 -->

**POS-0056 — An opened rook line and a bishop target. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | · | · | · | ♛ | · | ♚ | · |
| 7 | · | · | · | · | · | · | · | · |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | ♗ | · | · | ♙ |
| 1 | · | · | · | ♕ | ♖ | · | ♔ | · |

White: Kg1, Qd1, Re1, Be2, Ph2. Black: Kg8, Qe8, Ra8.

```fen
r3q1k1/8/8/8/8/8/4B2P/3QR1K1 w - - 0 1
```

<!-- DIAGRAM_END POS-0056 -->

**EXAMPLE-0056.** White's bishop on e2 stands in front of its rook on e1. The move `Bf3` opens the rook's line toward Black's queen on e8 and places the bishop on the diagonal toward the rook on a8. Two relationships change at once: a previously blocked rook attacks the queen, and the moved bishop attacks another rook. The opening of an attack by a different unit is the discovered-attack mechanism.

It is tempting to stop at two targets and announce a win. That would be premature. Black can consider checks such as `...Qe3+` or even `...Qxe1+`; these moves require analysis rather than visual dismissal. In the latter branch `Bf3 Qxe1+ Qxe1` is legal, so White's queen can recapture. We establish the geometry and one concrete transaction, not that every Black reply has been refuted or that the whole position has a certified optimal evaluation.

A discovered check is a special case where the uncovered unit checks the king. It can make the moved piece's new attack more urgent because the defender must answer check. Double check occurs when both the moved unit and the uncovered unit attack the king. Chapter 2 established the need to inspect the king's actual legal escapes. The terminology now helps identify why a candidate deserves examination without repeating the entire mating procedure.

The moved blocker need not be expendable, and its destination need not attack material. It may move to safety, close an escape square or protect the checking unit. Conversely, moving a blocker can discover an enemy attack against your own king and therefore be illegal. The same line-opening geometry can serve either side. Always ask whose rook, bishop or queen becomes active when the blocker leaves.

## 5.8 Historical laboratory: combinations are changing relationships

<!-- DIAGRAM_START POS-0058 -->

**POS-0058 — Hodges-Daniels before the final tactical sequence. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | · | · | ♚ | · | ♜ | · | · |
| 7 | ♟ | ♟ | ♟ | · | ♞ | · | · | ♟ |
| 6 | · | · | · | ♛ | ♕ | ♗ | · | · |
| 5 | · | · | · | ♙ | · | · | · | · |
| 4 | ♗ | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | ♙ | ♙ | ♙ | · | · | · | ♙ | ♙ |
| 1 | ♖ | · | · | · | · | · | ♔ | · |

White: Kg1, Qe6, Ra1, Ba4, Bf6, Pa2, Pb2, Pc2, Pg2, Ph2, Pd5. Black: Kd8, Qd6, Ra8, Rf8, Ne7, Pa7, Pb7, Pc7, Ph7.

```fen
r2k1r2/ppp1n2p/3qQB2/3P4/B7/8/PPP3PP/R5K1 w - - 3 21
```

<!-- DIAGRAM_END POS-0058 -->

**EXAMPLE-0058 — GAME-0011.** In Hodges–Daniels, Nashville, December 1886, the reported finish continues `21. Re1 Rxf6 22. Qg8+ Nxg8 23. Re8#`. The consulted historical source reproduces an earlier published report; the precise playing day and an original scoresheet are not established here. We annotate the final fragment, not every decision in the complete score. [SRC-0007]

The first rook move brings White's remaining rook to the open e-file. Black's played capture removes the rook from f8, a square that the final attack needs cleared. The queen's check then draws the knight from e7 to g8, opening e7 for the rook's path to e8. The final rook check operates along the eighth rank. These changes explain the recorded combination through clearance and deflection, rather than through a mysterious power attributed to the queen sacrifice itself.

The phrase draws the knight describes the played branch here. We do not claim that the entire sequence from the first diagram is forced against every legal defense. To establish that stronger conclusion would require checking Black's alternatives before the capture as well as alternatives after the queen move. The final position's mate is verified directly. This separation allows a historical example to teach a mechanism without lending unperformed analysis the authority of a proof.

<!-- DIAGRAM_START POS-0059 -->

**POS-0059 — Keres-Arlamowski before the final knight move. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | · | ♝ | ♛ | ♚ | ♝ | · | ♜ |
| 7 | ♟ | ♟ | · | ♞ | ♟ | ♟ | ♟ | ♟ |
| 6 | · | · | ♟ | · | · | ♞ | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | ♘ | · | · | · |
| 3 | · | · | · | · | · | ♘ | · | · |
| 2 | ♙ | ♙ | ♙ | ♙ | ♕ | ♙ | ♙ | ♙ |
| 1 | ♖ | · | ♗ | · | ♔ | ♗ | · | ♖ |

White: Ke1, Qe2, Ra1, Rh1, Bc1, Bf1, Nf3, Ne4, Pa2, Pb2, Pc2, Pd2, Pf2, Pg2, Ph2. Black: Ke8, Qd8, Ra8, Rh8, Bc8, Bf8, Nf6, Nd7, Pc6, Pa7, Pb7, Pe7, Pf7, Pg7, Ph7.

```fen
r1bqkb1r/pp1npppp/2p2n2/8/4N3/5N2/PPPPQPPP/R1B1KB1R w KQkq - 3 6
```

<!-- DIAGRAM_END POS-0059 -->

**EXAMPLE-0059 — GAME-0012.** In the commonly published Keres–Arłamowski miniature, Szczawno-Zdrój, 1950, White plays `6. Nd6#`. The knight checks the king on e8. Black's e7-pawn geometrically attacks d6, but moving it would open White's queen's e-file attack against that king. The pawn therefore cannot capture legally. Black's own knight on d7 also obstructs the queen on d8 from capturing the checking knight. [SRC-0015]

Each unit participates in a different relation: the queen pins, the attacking knight checks, the defending knight blocks, and the surrounding friendly pieces deny the king adjacent squares. The final result depends on all of them. Merely saying that a knight near the king produces a smothered mate omits the mechanisms that make this instance work. Reconstructing those mechanisms prepares the learner to recognize similar opportunities and, equally, positions where one missing blocker allows a defense.

The complete score retained in the registry has `4...Nd7 5. Qe2 Ngf6`, with the required starting-file disambiguation on Black's fifth move. This is also a continuity check with Chapter 3: an educational tactical account should preserve the source move order and canonical notation. The consulted game page is a secondary witness, not an original scoresheet; the exact date remains unspecified. Source confidence and terminal-position legality answer different questions.

<!-- DIAGRAM_START POS-0060 -->

**POS-0060 — Teed-Delmar before the queen sacrifice. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | ♞ | ♝ | ♛ | ♚ | ♝ | ♞ | · |
| 7 | ♟ | ♟ | ♟ | ♟ | ♟ | · | · | · |
| 6 | · | · | · | · | · | · | · | ♜ |
| 5 | · | · | · | · | · | · | ♟ | ♟ |
| 4 | · | · | · | ♙ | · | ♟ | · | · |
| 3 | · | · | · | ♗ | ♙ | · | ♗ | · |
| 2 | ♙ | ♙ | ♙ | · | · | ♙ | ♙ | ♙ |
| 1 | ♖ | ♘ | · | ♕ | ♔ | · | ♘ | ♖ |

White: Ke1, Qd1, Ra1, Rh1, Bd3, Bg3, Nb1, Ng1, Pa2, Pb2, Pc2, Pf2, Pg2, Ph2, Pe3, Pd4. Black: Ke8, Qd8, Rh6, Ra8, Bc8, Bf8, Nb8, Ng8, Pf4, Pg5, Ph5, Pa7, Pb7, Pc7, Pd7, Pe7.

```fen
rnbqkbn1/ppppp3/7r/6pp/3P1p2/3BP1B1/PPP2PPP/RN1QK1NR w KQq - 2 7
```

<!-- DIAGRAM_END POS-0060 -->

**EXAMPLE-0060 — GAME-0013.** The Teed–Delmar miniature, conventionally dated New York, 1896, reaches this position after `6...Rh6`. White has `7. Qxh5+`. In the played branch `7...Rxh5 8. Bg6#`, taking the queen vacates h6 and the bishop gives the final check along the diagonal to e8. The decisive final attacking unit is the bishop from d3. [SRC-0016]

There is another legal defense to the queen check: `7...Rg6`. It interposes on the diagonal from h5 through g6 and f7 toward e8. White answers `8. Qxg6#`. Thus a complete short mating argument needs both branches. A remembered account mentioning only the queen capture would leave an unexamined legal reply, even though the claimed mate remains correct once the second branch is supplied. This is exactly the completeness standard introduced in Chapter 2.

The surviving source discussion points to an 1897 magazine witness and challenges a claimed Greco attribution. We use the Teed–Delmar attribution with the year and place qualified by the consulted compilation, and do not manufacture a seventeenth-century origin. The opening move order includes `3. Bf4`, not an alternative bishop retreat that happens to transpose later. Historical precision requires preserving that distinction even when both routes would lead to the same teaching diagram.

## 5.9 When the apparent defender cannot act

<!-- DIAGRAM_START POS-0061 -->

**POS-0061 — A constructed trap ending: the bishop is pinned. Black to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | · | ♝ | · | ♚ | ♝ | ♞ | ♜ |
| 7 | ♟ | ♟ | ♟ | ♟ | · | ♘ | ♟ | ♟ |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | ♞ | ♛ | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | ♙ | ♙ | ♙ | ♙ | ♗ | ♙ | · | ♙ |
| 1 | ♖ | ♘ | ♗ | ♕ | ♔ | ♖ | · | · |

White: Ke1, Qd1, Ra1, Rf1, Bc1, Be2, Nb1, Nf7, Pa2, Pb2, Pc2, Pd2, Pf2, Ph2. Black: Ke8, Qe4, Ra8, Rh8, Bc8, Bf8, Nd4, Ng8, Pa7, Pb7, Pc7, Pd7, Pg7, Ph7.

```fen
r1b1kbnr/pppp1Npp/8/8/3nq3/8/PPPPBP1P/RNBQKR2 b Qkq - 1 7
```

<!-- DIAGRAM_END POS-0061 -->

**EXAMPLE-0061.** This constructed opening line reaches a position in which Black can play `...Nf3#`. White's bishop on e2 geometrically attacks f3. Nevertheless, `Bxf3` would expose White's king on e1 to Black's queen on e4 along the e-file. The bishop's apparent protection of f3 is unusable as a legal capture. The knight's check cannot be blocked, and the other king defenses fail; the resulting position is checkmate.

The construction is retained with a full initial-position replay, but no historical player names are attached to it. An opening trap can circulate under several names or acquire an invented game attribution. Its tactical mechanism does not depend on a historical anecdote. Nor does this ending prove that the opening family is unsound: it shows a particular sequence of choices ending in mate. Repertoire judgments belong to later chapters with appropriately broader analysis.

Compare this with the pinned e7-pawn in the Keres example. In each case, a geometrically available capture would uncover a queen line to the defender's king. The surface appearance differs, but the legal explanation is the same. That transfer is the aim of studying motifs. A pattern should become a reproducible question about the board, rather than a picture that works only in the exact diagram where it was first learned.

## 5.9.1 A threat must survive an adequate reply

When a move attacks a piece, name the threatened capture and then ask what would make it harmless. Moving the target is only one answer. The opponent may protect it, exchange the attacker, make a checking move, or threaten mate. Some defenses accomplish two tasks at once. The d7-pawn in the fork counterexample captures the knight and answers the check; the knight in the loose-bishop example captures the checking rook and restores king safety. These replies are effective because of their concrete effects, not because they fit a preferred defensive slogan.

This is also why an intervening move can invalidate a plausible exchange sequence. A player expects a recapture, but the opponent first makes a more urgent threat. Before assuming that your captured piece will be recaptured in the expected manner, inspect whether a check or mating threat changes the order. Conversely, an attempted intermediate move can fail if it does not actually answer an existing check. Legal priority is decisive; a threat against the opponent's queen cannot authorize leaving one's own king attacked.

For written analysis, replace an unsupported claim that the opponent must respond with a precise reason. The reason may be legal, as when only two moves answer a check, or evaluative, as when ignoring an attack appears to lose material. The first can often be enumerated completely; the second needs comparison with possible counterplay. If the comparison has not been performed, retain the candidate as a promising idea rather than a proven gain. This vocabulary protects both the student's calculation habits and the manuscript's evidence standards.

## 5.10 A disciplined tactical inspection

Begin by checking whether your king is in check and whether the opponent threatens an immediate terminal result. Then inspect checks, captures and direct threats as candidate-generating categories. Locate loose pieces, alignments with kings or queens behind blockers, and squares where one unit could attack multiple targets. This scan narrows attention; it does not promise that every candidate is good or that a quiet move cannot be best.

For each serious candidate, move the pieces mentally and rebuild the relations. Identify what the moved piece attacks now, what it stopped defending, and which lines it opened for both colors. Give the opponent a purposeful reply: capture the attacker if possible, move with check, remove a defender, interpose on a sliding line, or create a stronger threat. Continue until the proposed gain survives the most relevant resources you can identify.

Finally count the transaction and label the conclusion. A fork may win a queen for a knight, a skewer may exchange rook for queen, and a sacrifice may force mate without recovering any material. Alternatively, the candidate may simply create pressure whose objective sufficiency remains unverified. Naming that limit is useful analysis, not a failure of confidence. It tells the next analyst exactly which branch or assessment still needs work.

For practice, select one position from a recent game and describe a tactical relation before selecting a move. Name the attacker, the intervening unit if any, the target, and the legal reply that could invalidate your idea. Then change one feature mentally: remove a pawn defender, move the king off the line, or add a blocker. Explain whether the same motif still works. This links recognition to causation rather than memorization.

Chapter 6 will examine how pieces cooperate beyond an immediate combination. The foundation is already present: the knight that answers a rook check while another rook captures a bishop, the queen that pins a pawn so a knight can mate, and the bishop that opens a rook's line while taking up its own task. Tactical strength begins with seeing these relationships accurately and testing how they change after the opponent moves.

<!-- PROSE_END -->

## Exercises

Tasks progress from identification to refutation and evidence assessment. Complete solutions: [Exercise solutions](#exercise-solutions).

### PUZZLE-0071 — Foundation

Identify the loose Black unit in POS-0051 and one legal White capture.

### PUZZLE-0072 — Application

Analyze Rxa6 Re1+ in POS-0051. Can White answer profitably?

### PUZZLE-0073 — Application

Why is the king an unusable recapturer after Nxe7 in POS-0052?

### PUZZLE-0074 — Foundation

Is Nd4 legal in POS-0053? Identify the pin and the tactical consequence.

### PUZZLE-0075 — Application

Give the fork and enumerate the complete immediate defense set in POS-0054.

### PUZZLE-0076 — Application

Refute the same fork attempt in POS-0055 and explain the changed feature.

### PUZZLE-0077 — Foundation

Which two attacks appear after Bf3 in POS-0056?

### PUZZLE-0078 — Application

Examine Bf3 Qxe1+ in POS-0056. Give a legal reply and state the transaction so far.

### PUZZLE-0079 — Foundation

Describe the alignment and check in POS-0057. Which motif does it illustrate?

### PUZZLE-0080 — Application

Compute the net material change in Kc8 Rxb8+ Kxb8 from POS-0057.

### PUZZLE-0081 — Application

In the Hodges fragment, explain what Rxf6 and Nxg8 clear for the final attack.

### PUZZLE-0082 — Application

Explain why Nd6# works in POS-0059 despite Black pawn e7 attacking d6.

### PUZZLE-0083 — Diagnostic

What is the recorded Black move order before the Keres finish, and why preserve it?

### PUZZLE-0084 — Challenge

Prove mate after Qxh5+ in POS-0060 against both legal replies.

### PUZZLE-0085 — Application

Find the final move in POS-0061 and explain why the bishop cannot capture the knight.

### PUZZLE-0086 — Diagnostic

Does a pinned pawn cease to attack squares for the purpose of an enemy king move?

### PUZZLE-0087 — Foundation

Distinguish an existing attack from a threat and explain why neither automatically proves a material gain.

### PUZZLE-0088 — Transfer

Give a complete template for testing a newly noticed tactical motif in your own game.


## Sources and verification

SRC-0001 supplies the rules distinction between attacks and legal king-safety constraints. SRC-0007 supplies the reported Hodges–Daniels score; SRC-0015 the Keres–Arłamowski secondary score witness; SRC-0016 the Teed–Delmar score discussion and curated position metadata. Publication and playing dates are kept distinct. All commentary and exercise wording are original.

The registry checks every position and stated positive line. Keres and Teed final strategies include all defensive replies; Hodges is a played-line fragment. No engine or tablebase evaluation is claimed. Full historical scores remain factual records with fragment annotations, not completed serious full-game annotations. See the [Chapter evidence ledger](#chapter-evidence-ledger).


---

## Exercise solutions

Author explanations. Legal lines are registered; conceptual transfer tasks include completion criteria. No engine evaluations.

## PUZZLE-0071

The bishop on a6 is attacked by the rook on a1 and has no immediate geometric protector. Rxa6 is legal. This identifies a candidate and the absence of a direct recapture, not a general law that every loose piece can be taken safely. The next question examines a forcing reply rather than stopping at the first capture.

## PUZZLE-0072

Nxe1 captures the checking rook with the knight from f3 and removes the check. The knight destination is legal and no pin prevents the move. A check deserves attention, but its existence alone does not refute Rxa6. The diagnostic habit is to follow the check through its actual answers rather than allowing its notation suffix to end the calculation.

## PUZZLE-0073

Moving the king from e8 to e7 would place it on the open line of White rook e1. Therefore Kxe7 is illegal. The knight had a geometrically adjacent king, but that king cannot perform this particular recapture. A defender count must test the resulting king safety rather than simply count adjacent friendly units.

## PUZZLE-0074

Nd4 is legal because the rear target is the queen on e8, not the king. The pin is relative. White can answer Bxe8, capturing the exposed queen along b5-c6-d7-e8. Legality and desirability are different judgments. A statement that Black cannot legally move the knight would be a rules error.

## PUZZLE-0075

Ne6+ checks the king on f8 and attacks the queen on c7. The legal replies are Kg8, Ke8, Kf7 and Ke7. After each, Nxc7 is legal; after Ke8 it is written Nxc7+ because the new knight also checks e8. The reply set supports the local queen-capture claim, not an unperformed full ending evaluation.

## PUZZLE-0076

After Ne6+, dxe6 captures the knight and answers check. The Black pawn on d7 supplies a legal attack on the landing square; it is not pinned to the king on f8. The two targets remain at fork distance, but the knight cannot assume it will survive to take the queen. Check the landing square before celebrating the targets.

## PUZZLE-0077

The bishop vacates e2, opening the rook e1 line to the queen e8. On f3 the bishop also attacks the rook a8 along e4-d5-c6-b7-a8. This is a discovered rook attack combined with the moved bishop attack. Establishing both rays is a geometric claim, not yet a proof of a forced net gain against all replies.

## PUZZLE-0078

White can play Qxe1, using the queen from d1 to capture Black queen on e1 and answer check. Black has taken a rook but lost a queen, a four-unit relative cost under the teaching scale. This is one conditional line; Black has other possible replies to Bf3, including checks that require their own examination. Do not label the entire position solved from this branch alone.

## PUZZLE-0079

White rook b1 checks Black king b7, with Black queen b8 behind the king on the same file. Moving the king off the file exposes the queen. This is a skewer alignment. The king must answer the check, but the diagram does not force the particular c8 destination used in the illustrative line.

## PUZZLE-0080

White takes a queen valued at nine and loses a rook valued at five, improving the relative ledger by four. The captured queen is not free because the king recaptures. The final material can be counted separately; the exercise establishes the transaction in this legal branch without using an unperformed tablebase evaluation to claim a game-theoretic result.

## PUZZLE-0081

In Re1 Rxf6 Qg8+ Nxg8 Re8#, the played rook capture vacates f8, and the knight capture moves the knight away from e7. White rook can then travel up the e-file to e8 and give the terminal check along the eighth rank. This explains the recorded mechanism. It does not establish that the capture sequence was forced from the first diagram against every alternative.

## PUZZLE-0082

The e7-pawn cannot capture on d6 because leaving the e-file would expose Black king e8 to White queen e2. The knight check cannot be blocked. Black knight d7 obstructs the queen d8 line toward d6, and the king adjacent squares are unavailable. The generated legal reply set is empty. Geometric pawn protection therefore does not provide a legal defense.

## PUZZLE-0083

The retained score has Nd7 on Black fourth move, followed by Ngf6 on Black fifth move after Qe2. Both Black knights could legally reach f6, so the starting-file information is required. A transposing alternative order must not silently replace the consulted historical score. Notation precision and provenance remain relevant even in a six-move tactical miniature.

## PUZZLE-0084

Black can play Rxh5 or Rg6. After Rxh5, Bg6# mates. After Rg6, Qxg6# mates. The latter defense interposes on the diagonal toward e8 and must not be omitted merely because the played branch takes the queen. The saved strategy certificate covers both replies, so the short mate claim is stronger than a replay of the familiar line alone.

## PUZZLE-0085

Black plays Nf3#. The bishop e2 geometrically attacks f3, but Bxf3 would open the queen e4 line to White king e1 and is illegal. No legal king defense remains. The line is registered as an author-constructed opening sequence, with no invented historical player attribution and no claim that every opening choice leading to it is forced.

## PUZZLE-0086

No. The rules define attacks even when moving the attacking piece would expose its own king. The separate statement that the pawn cannot legally recapture a knight in this line does not remove all its attacks from the king-safety map. Keep the broader attack definition separate from the legality of the particular capture being analyzed.

## PUZZLE-0087

An attack is a present geometric relation toward a square with occupancy considered. A threat proposes a future action whose consequences matter if inadequately met. A protected target may be attacked without being profitably capturable; a mating threat may concern an empty square. A gain requires testing legal defenses, counterthreats and the final net transaction.

## PUZZLE-0088

Record the exact position and turn; name the attacker, target and any blocker or rear target; propose a legal candidate; update opened and abandoned lines; examine captures, checks and other relevant replies; count material after recaptures; and label the result as a proven local fact or a provisional assessment. A completed personal example must supply actual moves, not just the motif name. No unique game answer can be inferred without a supplied position.


---

## Chapter evidence ledger

Run 003 · 10 November 2026. Author self-review; independent review pending.

| Claim | Registry evidence | Classification / boundary |
|---|---|---|
| Geometric attacks versus legal recaptures | SRC-0001 Arts. 3.1.3/3.9; POS-0052/0059/0061 illegal UCI fixtures | Rules distinction; pinned attacks still count for king safety. |
| Loose bishop and harmless check | POS-0051 Rxa6 Re1+ Nxe1 | Legal local line; checks require actual reply analysis. |
| Relative pin | POS-0053 Nd4 Bxe8 | Knight move legal; rear queen exposed. Not a forced entire-position evaluation. |
| Knight fork and pawn counterexample | POS-0054 four-king-reply set / POS-0055 dxe6 | Queen capture available after each reply in first position; added pawn refutes attempt in second. |
| Discovered attacks | POS-0056 attack-ray tests and Qxe1+ Qxe1 | Both targets attacked; Black alternatives not exhaustively evaluated. |
| Skewer transaction | POS-0057 Kc8 Rxb8+ Kxb8 | Conditional queen-for-rook transaction; not a free queen or asserted endgame result. |
| Hodges final mechanism | POS-0058 / GAME-0011 | Played fragment legal and endpoint mate; earlier defensive alternatives not resolved. |
| Keres final mate | POS-0059 / GAME-0012 | Immediate mate and illegal e7-d6 defense verified; secondary historical witness. |
| Teed final mate | POS-0060 / GAME-0013 | Complete three-ply strategy including Rxh5 and Rg6; exact-day unknown. |
| Constructed trap | POS-0061 legal replay plus mate/illegal bishop tests | No historical attribution or opening soundness verdict. |

11 diagrams, 11 example records, 18 original exercises with explanatory keys, three primary factual game records. Keres and Teed final strategy certificates include every defensive reply. No engine or tablebase was run; nonterminal strategic sufficiency is unverified beyond the explicit local claims.

Machine outcomes and current counts: counts.json and check_results.json. Draft completion is not publication certification.


## Bibliographic records used

1. FIDE. *Laws of Chess taking effect from 1 January 2023*. Approved 7 August 2022. English authentic text. https://handbook.fide.com/chapter/E012023. Accessed 10 November 2026. [SRC-0001]

7. Winter, Edward. “Morphy v the Duke and Count.” *Chess Notes*. Page includes an addition dated 10 March 2026. https://www.chesshistory.com/winter/extra/morphy.html. Accessed 10 November 2026. [SRC-0007]

15. Chesszz. “The Six-Move Mate — Paul Keres vs Edward Arłamowski, 1950.” https://chesszz.com/games/smothered.html . Secondary complete-score witness; original scoresheet not inspected. [SRC-0015]

16. Winter, Edward. “Gioacchino Greco,” item 4561. https://www.chesshistory.com/winter/extra/greco.html . Teed–Delmar score and attribution caution. Corroborating position metadata: William T. Harvey, 1896 collection, https://wtharvey.com/mdcccxcvi.html . [SRC-0016]

Consulted 10 November 2026. Full source limitations are retained in the project source register and evidence ledger.

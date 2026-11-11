# Chapter 3 — Recording and Reconstructing Chess

**Chapter identifier:** CH-01-03  
**Prerequisites:** CH-01-01 and CH-01-02.  
**Learning objectives:** Write unambiguous standard algebraic notation; encode and reconstruct complete FEN fields; read PGN metadata and variations; distinguish an illegal move, noncanonical notation, a corrupted state, and an unsupported historical attribution.  
**Reader's task:** Reconstruct the examples before consulting the diagrams. Notation is a means of making chess arguments reproducible, not a substitute for understanding their positions.

<!-- PROSE_START -->

## 3.1 A record is an argument another reader can reproduce

A chess explanation can be correct in the author's imagination and still fail on the page. A knight move may omit the information that identifies its origin. A variation may start one turn too late. A diagram may show the right pieces but the wrong side to move. These are substantive errors because they prevent another reader from reconstructing the claimed argument.

Chapter 2 required completeness about defensive resources. This chapter requires completeness about the record itself. We distinguish three objects: a move in a known position, a position with its relevant state fields, and a game with history and provenance. Standard algebraic notation identifies the first, FEN records the second, and PGN organizes the third. None does every job by itself.

Think of an annotation as a sequence of reproducible instructions. The starting state must be identified, each instruction must determine a legal action, and every branch must return to a specified earlier state. Historical claims add another obligation: the instructions must correspond to the actual source rather than a plausible replacement. Our examples will therefore include not only notation rules but also procedures for finding the first point where a record goes wrong.

## 3.2 The components of standard algebraic notation

Chapter 1 introduced piece letters, destinations, captures and check signs. We now treat them as a systematic encoding. A normal non-pawn move begins with its piece letter and ends with the destination square, adding origin information only when needed. A capture inserts `x` before the destination. A pawn advance gives the destination alone; a pawn capture includes the starting file. Promotion adds an equals sign and the chosen piece letter in this book's canonical form.

Check and checkmate suffixes describe the resulting position. The plus sign means check; the hash sign means checkmate. We use a single plus sign for double check as well: the double-check mechanism belongs in the explanation rather than an invented additional movement instruction. A missing or mistaken suffix can change what an annotation appears to prove, even when a permissive program can infer the intended legal move.

Castling uses `O-O` or `O-O-O`, with letters rather than zeros in canonical PGN output. Older print sources and some imported records use zero-like forms. Normalizing the typography can be legitimate if the original form is retained where provenance matters. It does not authorize changing the move. An exchange of typography and an alteration of chess content should never share an undifferentiated label such as cleaned up.

En passant is recorded as a pawn capture to its destination. The move's special mechanism follows from the board and preceding move; a separate explanation can say en passant. Likewise, promotion notation identifies what the pawn becomes rather than relying on the reader to assume a queen. These conventions preserve precisely the information needed to reconstruct the action. [SRC-0002, §8.2.3]

## 3.3 Disambiguation begins with legal candidates

<!-- DIAGRAM_START POS-0025 -->

**POS-0025 — Two knights need starting-file disambiguation. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | · | · | ♚ | · |
| 7 | · | · | · | · | · | · | · | · |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | · |
| 1 | · | ♘ | · | · | · | ♘ | ♔ | · |

White: Kg1, Nb1, Nf1. Black: Kg8.

```fen
6k1/8/8/8/8/8/8/1N3NK1 w - - 0 1
```

<!-- DIAGRAM_END POS-0025 -->

**EXAMPLE-0024.** Both White knights can legally reach d2. The move from b1 is `Nbd2`, and the move from f1 is `Nfd2`. The inserted letter is the starting file; d2 remains the destination. Writing `Nd2` would fail to identify which knight moved. Adding a file does not claim anything about which choice is strategically superior.

When comparing candidates for disambiguation, include only pieces of the same kind that can legally reach the destination. A bishop and a queen sharing a diagonal do not create ambiguity because their leading piece letters differ. A knight geometrically able to reach a square but pinned so that moving there would expose its king also does not create ambiguity. Legality determines the candidate set before notation resolves its members.

<!-- DIAGRAM_START POS-0026 -->

**POS-0026 — Two rooks need starting-rank disambiguation. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | · | · | ♚ | · |
| 7 | · | · | · | · | · | · | · | · |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | ♖ | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | · |
| 1 | ♖ | · | · | · | · | · | ♔ | · |

White: Kg1, Ra1, Ra3. Black: Kg8.

```fen
6k1/8/8/8/8/R7/8/R5K1 w - - 0 1
```

<!-- DIAGRAM_END POS-0026 -->

**EXAMPLE-0025.** The two rooks on a1 and a3 can both reach a2. Their starting file is identical, so a file letter would not distinguish them. Their ranks differ: the correct moves are `R1a2` and `R3a2`. Notice the order of the information. The digit before a2 describes the origin rank; it is not part of a strangely enlarged square name.

The canonical preference is to use a starting file when that alone distinguishes the move. If the file does not suffice but the rank does, use the rank. If neither alone suffices, use both. This is a rule of unambiguous encoding, not a request to put the complete origin square into every ordinary move. Over-specification may be intelligible to a program while differing from canonical SAN.

<!-- DIAGRAM_START POS-0027 -->

**POS-0027 — Three queens can require both file and rank. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | · | · | ♚ | · |
| 7 | · | · | · | · | · | · | · | · |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | ♕ | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | · |
| 1 | ♕ | · | ♕ | · | · | · | ♔ | · |

White: Kg1, Qa1, Qc1, Qa3. Black: Kg8.

```fen
6k1/8/8/8/8/Q7/8/Q1Q3K1 w - - 0 1
```

<!-- DIAGRAM_END POS-0027 -->

**EXAMPLE-0026.** Three White queens occupy a1, a3, and c1. Each can legally reach c3. For the a1-queen, the file alone does not distinguish it from the a3-queen, and the rank alone does not distinguish it from the c1-queen. Its move is therefore `Qa1c3`. The other two moves are `Q3c3` and `Qcc3`. The unusual number of queens is permitted by promotion; this constructed arrangement is not attributed to a historical game.

<!-- DIAGRAM_START POS-0028 -->

**POS-0028 — An absolutely pinned knight does not cause SAN ambiguity. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | ♜ | · | · | ♚ |
| 7 | · | · | · | · | · | · | · | · |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | ♘ | · | ♘ | · |
| 1 | · | · | · | · | ♔ | · | · | · |

White: Ke1, Ne2, Ng2. Black: Kh8, Re8.

```fen
4r2k/8/8/8/8/8/4N1N1/4K3 w - - 0 1
```

<!-- DIAGRAM_END POS-0028 -->

**EXAMPLE-0027.** White's knight on e2 is absolutely pinned by Black's rook on e8 against the king on e1. Both the e2- and g2-knights have the geometric displacement to f4, but only the g2-knight can legally make that move. Its SAN is simply `Nf4`. The illegal e2 move is excluded before disambiguation. This applies Chapter 2's distinction between movement geometry and legal action to the writing of a score.

A useful procedure is to identify the destination, enumerate legal same-type candidates, and then supply the least origin information that distinguishes the selected one. Do not infer ambiguity merely because two pieces look close to the destination. Conversely, do not omit it because one candidate seems more sensible. Notation records the move that was chosen, including choices an annotator might dislike.

### A checking suffix cannot substitute for an origin

<!-- DIAGRAM_START POS-0037 -->

**POS-0037 — A check suffix does not replace source disambiguation. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | · | ♚ | · | · |
| 7 | · | · | · | · | · | · | · | · |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | ♘ | · | · | · | ♘ | · | · |
| 2 | · | · | · | · | · | · | · | · |
| 1 | · | · | · | · | · | ♖ | ♔ | · |

White: Kg1, Rf1, Nb3, Nf3. Black: Kf8.

```fen
5k2/8/8/8/8/1N3N2/8/5RK1 w - - 0 1
```

<!-- DIAGRAM_END POS-0037 -->

**EXAMPLE-0037.** Two White knights, on b3 and f3, can reach d4. Moving the f3-knight uncovers the rook on f1 against Black's king on f8, whereas moving the b3-knight leaves that rook obstructed. The correct tokens are `Nfd4+` and `Nbd4`. A reader might expect the plus sign alone to identify the former, but canonical SAN still requires the starting file. The notation rule resolves ambiguity among legal moves to the destination before appending the resulting check status.

This detail matters because notation is a standardized interface, not a competition to omit the largest possible number of characters. A human could infer a unique action from some unconventional description, yet a canonical record must apply the same construction rules everywhere. The suffix describes a consequence of the action; it does not replace the information identifying the actor. Our deliberate token `Nd4+` remains ambiguous in the tested parser as well as failing the canonical construction.

The example also shows why disambiguation is a local question. The knights' possible routes and the rook's discovered line are evaluated in this position. Move the rook away, and the checking distinction disappears while the need to distinguish the knights remains. Pin one knight so that its move becomes illegal, and the candidate set changes. A notation habit built on legally updating the board survives these alterations; one built on memorized strings does not.

For recording practice, state the intended origin and destination first, generate the legal same-type candidate set, and only then write the SAN token and verify its suffix. In a handwritten score this can be a brief mental check. In a program it can be tested by generating canonical SAN from the legal move and comparing it with the input. The procedure catches two distinct defects: failure to identify a source piece and failure to describe the resulting check accurately.

## 3.4 Capturing promotion as a complete instruction

<!-- DIAGRAM_START POS-0029 -->

**POS-0029 — A capturing promotion with check. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | · | · | · | ♜ |
| 7 | · | · | · | · | · | · | ♙ | · |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | · |
| 1 | ♔ | · | · | · | · | · | · | ♚ |

White: Ka1, Pg7. Black: Kh1, Rh8.

```fen
7r/6P1/8/8/8/8/8/K6k w - - 0 1
```

<!-- DIAGRAM_END POS-0029 -->

**EXAMPLE-0028.** White's g7-pawn can capture the rook on h8 and promote with check. Choosing a queen gives `1. gxh8=Q+`; choosing a rook gives `1. gxh8=R+`. Bishop and knight promotion are also legal, written `gxh8=B` and `gxh8=N`, but do not give check in this position. The notation combines the pawn's starting file, capture, destination, promotion choice and verified suffix.

Each element answers a different reconstruction question. The starting file identifies which pawn captured; the destination tells you where to place the new piece; the promotion letter tells you its identity. The captured rook disappears from h8, and White no longer has a pawn on g7. The plus sign follows from the resulting line to Black's king on h1. Replacing it with a hash sign would make a stronger claim that has not been established by the mere fact of promotion.

Different software interfaces may encode the same action differently. A coordinate representation such as `g7h8q` identifies origin, destination and promotion choice without SAN's contextual piece letter or capture sign. That is not a second chess move. It is another representation of the same move. When exchanging analysis, identify the representation rather than mixing its conventions into one hybrid score. [SRC-0005]

## 3.5 Constructing FEN from a real position

FEN has six fields separated by spaces. Read piece placement from the eighth rank down to the first, each rank from file a to h. A slash separates ranks. Upper-case piece letters represent White and lower-case letters Black; a digit compresses that many consecutive empty squares. Every rank must expand to exactly eight squares. A digit counts empties, not pieces and not a rank number.

<!-- DIAGRAM_START POS-0031 -->

**POS-0031 — Traditional FEN after one e4. Black to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | ♞ | ♝ | ♛ | ♚ | ♝ | ♞ | ♜ |
| 7 | ♟ | ♟ | ♟ | ♟ | ♟ | ♟ | ♟ | ♟ |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | ♙ | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | ♙ | ♙ | ♙ | ♙ | · | ♙ | ♙ | ♙ |
| 1 | ♖ | ♘ | ♗ | ♕ | ♔ | ♗ | ♘ | ♖ |

White: Ke1, Qd1, Ra1, Rh1, Bc1, Bf1, Nb1, Ng1, Pa2, Pb2, Pc2, Pd2, Pf2, Pg2, Ph2, Pe4. Black: Ke8, Qd8, Ra8, Rh8, Bc8, Bf8, Nb8, Ng8, Pa7, Pb7, Pc7, Pd7, Pe7, Pf7, Pg7, Ph7.

```fen
rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1
```

<!-- DIAGRAM_END POS-0031 -->

**EXAMPLE-0030.** After `1. e4`, the first field shows an entirely unchanged Black army on ranks eight and seven, an empty sixth and fifth rank, White's pawn on e4, an empty third rank, seven remaining White pawns on the second, and the original White back rank. The fourth-rank segment `4P3` means four empty squares, a White pawn, and three empties. It is an encoding of occupancy, not a description of pawn value or movement.

The active-color field is `b`, because Black moves next. The castling field remains `KQkq`, describing retained potential rights, not a declaration that castling is presently legal through the occupied routes. The en passant target field is `e3` under the traditional FEN convention. No Black pawn can actually make that capture here. A target field can record the last double advance even when no legal capture is available.

The half-move counter is zero because a pawn has moved. The full-move number remains one because Black has not yet completed the first pair of turns. The half-move counter resets after any pawn move or capture; otherwise it increases by one per ply. The full-move number increases after Black's move. These fields answer different questions and should be updated independently. [SRC-0002, §16.1.3]

<!-- DIAGRAM_START POS-0032 -->

**POS-0032 — Reconstructing the position after three Nc3. Black to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | ♞ | ♝ | · | ♚ | ♝ | ♞ | ♜ |
| 7 | ♟ | ♟ | ♟ | · | ♟ | ♟ | ♟ | ♟ |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | ♛ | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | ♘ | · | · | · | · | · |
| 2 | ♙ | ♙ | ♙ | ♙ | · | ♙ | ♙ | ♙ |
| 1 | ♖ | · | ♗ | ♕ | ♔ | ♗ | ♘ | ♖ |

White: Ke1, Qd1, Ra1, Rh1, Bc1, Bf1, Ng1, Nc3, Pa2, Pb2, Pc2, Pd2, Pf2, Pg2, Ph2. Black: Ke8, Qd5, Ra8, Rh8, Bc8, Bf8, Nb8, Ng8, Pa7, Pb7, Pc7, Pe7, Pf7, Pg7, Ph7.

```fen
rnb1kbnr/ppp1pppp/8/3q4/8/2N5/PPPP1PPP/R1BQKBNR b KQkq - 1 3
```

<!-- DIAGRAM_END POS-0032 -->

**EXAMPLE-0031.** Reconstruct `1. e4 d5 2. exd5 Qxd5 3. Nc3`, already used to teach captures in Chapter 1, but now encode every field. Black is to move on move three. White's e-pawn and Black's d-pawn have both disappeared, Black's queen stands on d5, and the White b1-knight stands on c3. The last capture reset the half-move counter, and the subsequent knight move increased it to one. No en passant target remains.

The second-rank placement is `PPPP1PPP`, preserving the absence of the e-pawn. The first rank is `R1BQKBNR`, preserving the knight's departure from b1. Black's back rank is `rnb1kbnr`, preserving the queen's departure from d8. Encoding these changes independently provides a strong check against ghost pieces. The diagram, prose and FEN should agree because each represents the same reconstruction, not because one was copied uncritically from another.

## 3.6 Two identical arrangements can have different rights

A piece-placement field is not a complete game state. Castling rights and an en passant opportunity can differ while every piece occupies the same square. We will use legal replays to demonstrate the difference, avoiding an invented history attached to a convenient diagram.

**EXAMPLE-0029.** Begin from Chapter 1 POS-0004, after `1. e4 e5 2. Nf3 Nc6 3. Bc4 Nf6`. Play `4. Kf1 Be7 5. Ke1 Bf8`. All the pieces return to the same arrangement, but White's king has moved. White has lost both castling rights. Black's king and rooks have not moved, so Black's rights survive. The new FEN castling field is `kq`, not `KQkq`.

<!-- DIAGRAM_START POS-0030 -->

**POS-0030 — Same occupancy after the king returns, different castling rights. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | · | ♝ | ♛ | ♚ | ♝ | · | ♜ |
| 7 | ♟ | ♟ | ♟ | ♟ | · | ♟ | ♟ | ♟ |
| 6 | · | · | ♞ | · | · | ♞ | · | · |
| 5 | · | · | · | · | ♟ | · | · | · |
| 4 | · | · | ♗ | · | ♙ | · | · | · |
| 3 | · | · | · | · | · | ♘ | · | · |
| 2 | ♙ | ♙ | ♙ | ♙ | · | ♙ | ♙ | ♙ |
| 1 | ♖ | ♘ | ♗ | ♕ | ♔ | · | · | ♖ |

White: Ke1, Qd1, Ra1, Rh1, Bc1, Bc4, Nb1, Nf3, Pa2, Pb2, Pc2, Pd2, Pf2, Pg2, Ph2, Pe4. Black: Ke8, Qd8, Ra8, Rh8, Bc8, Bf8, Nc6, Nf6, Pe5, Pa7, Pb7, Pc7, Pd7, Pf7, Pg7, Ph7.

```fen
r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w kq - 8 6
```

<!-- DIAGRAM_END POS-0030 -->

The full-move and half-move fields also differ from the earlier record because time has passed. Losing castling rights does not reset the fifty-move counter: these particular king and bishop moves neither move a pawn nor capture. This distinction prevents the vague label irreversible from being used as an incorrect update rule. A change that matters to repetition need not be a reset event for the half-move counter.

**EXAMPLE-0032.** Begin instead from Chapter 1 POS-0006, immediately after `1. e4 a6 2. e5 d5`. Continue `3. Nf3 Nf6 4. Ng1 Ng8`. The knights return and the pawn arrangement is unchanged, but White's opportunity to capture en passant has expired. The new record has no en passant target. The older and newer arrangements are therefore not interchangeable as complete instructions for a move puzzle.

<!-- DIAGRAM_START POS-0033 -->

**POS-0033 — The en passant opportunity has expired despite restored occupancy. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | ♞ | ♝ | ♛ | ♚ | ♝ | ♞ | ♜ |
| 7 | · | ♟ | ♟ | · | ♟ | ♟ | ♟ | ♟ |
| 6 | ♟ | · | · | · | · | · | · | · |
| 5 | · | · | · | ♟ | ♙ | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | ♙ | ♙ | ♙ | ♙ | · | ♙ | ♙ | ♙ |
| 1 | ♖ | ♘ | ♗ | ♕ | ♔ | ♗ | ♘ | ♖ |

White: Ke1, Qd1, Ra1, Rh1, Bc1, Bf1, Nb1, Ng1, Pa2, Pb2, Pc2, Pd2, Pf2, Pg2, Ph2, Pe5. Black: Ke8, Qd8, Ra8, Rh8, Bc8, Bf8, Nb8, Ng8, Pd5, Pa6, Pb7, Pc7, Pe7, Pf7, Pg7, Ph7.

```fen
rnbqkbnr/1pp1pppp/p7/3pP3/8/8/PPPP1PPP/RNBQKBNR w KQkq - 4 5
```

<!-- DIAGRAM_END POS-0033 -->

These examples make a practical editing rule necessary. If a source supplies only a diagram, do not infer castling rights from kings and rooks standing at home or an en passant opportunity from adjacent pawns. Record the missing history or qualify the analysis. A diagram may be sufficient for a particular question, such as a direct mating move that does not involve those rights, without supplying every field needed for all possible questions.

## 3.7 PGN separates identity, moves, and comments

A PGN game normally begins with tag pairs in square brackets and continues with movetext. The standard seven-tag roster identifies Event, Site, Date, Round, White, Black, and Result. Unknown data are represented with the format's explicit unknown markers. A precise-looking invented date is worse evidence than an honestly incomplete one. Additional project tags can identify sources and stable game records without changing the legal moves.

The Date field describes the game date, not the date an analyst accessed the web page. Those belong in separate metadata. The Result field records the outcome of the game; a fragment's terminal marker can be `*` when no result is asserted for the fragment. A historical result must not be inferred from the final board alone. Resignation and agreement can end games at positions with legal moves remaining.

Réti–Tartakower provides a useful complete-score example because the historical record used here ends at a checking position rather than a played mate:

```pgn
[Event "Vienna casual game"]
[Site "Vienna"]
[Date "1910.??.??"]
[Round "?"]
[White "Reti, Richard"]
[Black "Tartakower, Savielly"]
[Result "1-0"]

1. e4 c6 2. d4 d5 3. Nc3 dxe4 4. Nxe4 Nf6 5. Qd3 e5
6. dxe5 Qa5+ 7. Bd2 Qxe5 8. O-O-O Nxe4 9. Qd8+ Kxd8
10. Bg5+ 1-0
```

This record contains nineteen plies. The result reports White's win, while the final plus sign reports a double check. There is no contradiction: the sourced endpoint is resignation, and Chapter 2 separately verifies the possible mating continuations. The score does not acquire an extra Black move merely because adding it would make the ending more satisfying to a reader. The full file also records its source and uncertainty notes. [SRC-0006]

Braces in PGN introduce a comment. Comments may explain an idea, report a source limitation, or distinguish an analytical continuation from a played move. They should not be treated as instructions to change the position. Similarly, an annotator's question or exclamation mark expresses a judgment, not a new move. In software, numerical annotation glyphs often carry these judgments in a standardized form. Their presence does not validate the judgment.

## 3.8 Variations return to a branch point

**EXAMPLE-0036.** Consider this constructed record:

```pgn
1. e4 e5 (1... c5 2. Nf3) 2. Nf3 *
```

The parenthesized sequence supplies an alternative to Black's first move. To play it, return to the position after `1. e4`, then play `1...c5` and `2. Nf3`. On leaving the parentheses, return to the mainline position after `1...e5` before playing its second White move. The two lines do not share all their pieces' destinations: one has Black's pawn on c5, the other on e5.

A variation is attached to a move but begins by replacing that move from the preceding position. This is the reason annotations can look syntactically neat while being attached to the wrong branch. A move legal in one branch may be illegal in the other, or it may remain legal but have a different tactical meaning. Correct parentheses alone do not establish correct reconstruction.

When replaying a complicated annotation, keep a small position checkpoint at the branch root. For a human reader, this may be a reset on a physical board. For a program, it is a saved board state and history stack. On returning, verify whose turn it is before continuing. These modest habits prevent analytical errors that otherwise masquerade as difficult visualization problems. The method is pedagogical; it does not imply that a physical board is required for strong calculation.

## 3.9 Notation in two modern championship fragments

Historical masterpieces are useful, but notation is equally necessary in ordinary contemporary play. Two further games from the 2013 Carlsen–Anand match show starting-file disambiguation without requiring an exotic constructed army. The complete factual scores have been transcribed from contemporary reports, while the comments here concern recording rather than opening superiority.

<!-- DIAGRAM_START POS-0034 -->

**POS-0034 — Anand-Carlsen 2013 game two before thirteen Ngf6. Black to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | · | · | ♛ | ♚ | · | ♞ | ♜ |
| 7 | ♟ | ♟ | · | ♞ | ♝ | ♟ | ♟ | · |
| 6 | · | · | ♟ | · | ♟ | · | · | ♟ |
| 5 | · | · | · | · | ♘ | · | · | · |
| 4 | · | · | · | ♙ | · | ♙ | · | ♙ |
| 3 | · | · | ♙ | ♕ | · | · | ♘ | · |
| 2 | ♙ | ♙ | · | ♗ | · | · | ♙ | · |
| 1 | ♖ | · | · | · | ♔ | · | · | ♖ |

White: Ke1, Qd3, Ra1, Rh1, Bd2, Ng3, Ne5, Pa2, Pb2, Pg2, Pc3, Pd4, Pf4, Ph4. Black: Ke8, Qd8, Ra8, Rh8, Be7, Nd7, Ng8, Pc6, Pe6, Ph6, Pa7, Pb7, Pf7, Pg7.

```fen
r2qk1nr/pp1nbpp1/2p1p2p/4N3/3P1P1P/2PQ2N1/PP1B2P1/R3K2R b KQkq - 2 13
```

<!-- DIAGRAM_END POS-0034 -->

**GAME-0005 / EXAMPLE-0033.** In Anand–Carlsen, Chennai, 10 November 2013, the position after `13. Bd2` contains Black knights on d7 and g8. Both can legally reach f6. Carlsen's recorded move is `13...Ngf6`, identifying the knight from the g-file. The continuation `14. O-O-O O-O` then relocates both kings and the associated rooks. Writing merely `Nf6` would erase a real choice, even if a reader familiar with the opening could guess the intended move. [SRC-0009]

<!-- DIAGRAM_START POS-0035 -->

**POS-0035 — Carlsen-Anand 2013 game three before seven Nge7. Black to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | · | ♝ | ♛ | ♚ | · | ♞ | ♜ |
| 7 | ♟ | ♟ | ♟ | · | · | ♟ | ♝ | ♟ |
| 6 | · | · | ♞ | · | · | · | ♟ | · |
| 5 | · | · | · | · | ♟ | · | · | · |
| 4 | · | · | ♕ | · | · | · | · | · |
| 3 | · | · | ♘ | · | · | ♘ | ♙ | · |
| 2 | ♙ | ♙ | · | ♙ | ♙ | ♙ | ♗ | ♙ |
| 1 | ♖ | · | ♗ | · | ♔ | · | · | ♖ |

White: Ke1, Qc4, Ra1, Rh1, Bc1, Bg2, Nc3, Nf3, Pa2, Pb2, Pd2, Pe2, Pf2, Ph2, Pg3. Black: Ke8, Qd8, Ra8, Rh8, Bg7, Bc8, Nc6, Ng8, Pe5, Pg6, Pa7, Pb7, Pc7, Pf7, Ph7.

```fen
r1bqk1nr/ppp2pbp/2n3p1/4p3/2Q5/2N2NP1/PP1PPPBP/R1B1K2R b KQkq - 0 7
```

<!-- DIAGRAM_END POS-0035 -->

**GAME-0006 / EXAMPLE-0034.** In Carlsen–Anand, Chennai, 12 November 2013, the knights on c6 and g8 can both legally reach e7 after White's seventh move. The recorded `7...Nge7` identifies the latter. The next pair of castling moves uses the same special notation as before. This example transfers the rule to another destination and another opening position: the origin information is generated by the legal alternatives, not a list of memorized opening tokens. [SRC-0010]

A correct transcription preserves these small details because they determine later piece routes. Replacing the g8-knight by the c6-knight may produce an initially legal position but a different game. Legality is thus necessary without being sufficient for source fidelity. Two alternative moves can both be legal, yet only one belongs to the cited score.

## 3.10 Why FEN cannot certify repetition by itself

A six-field FEN does not preserve the full sequence of previous positions. The half-move counter supplies an elapsed-move quantity, not a list of arrangements. One cannot reconstruct repetition counts by inspecting that counter or by observing a familiar-looking placement. The needed evidence is the game history with the relevant rights and side to move accounted for.

<!-- DIAGRAM_START POS-0036 -->

**POS-0036 — Game two final position with an intended-move repetition claim available. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | ♜ | · | · | ♜ | ♚ | · |
| 7 | · | · | · | · | ♝ | ♟ | ♟ | · |
| 6 | · | · | · | · | ♟ | · | · | ♟ |
| 5 | ♟ | ♟ | · | ♟ | ♙ | · | · | ♙ |
| 4 | · | · | · | ♙ | · | · | · | · |
| 3 | · | · | ♙ | · | · | ♖ | · | · |
| 2 | ♙ | ♙ | · | ♗ | · | · | ♙ | · |
| 1 | · | · | ♔ | · | · | ♖ | · | · |

White: Kc1, Rf1, Rf3, Bd2, Pa2, Pb2, Pg2, Pc3, Pd4, Pe5, Ph5. Black: Kg8, Rc8, Rf8, Be7, Pa5, Pb5, Pd5, Pe6, Ph6, Pf7, Pg7.

```fen
2r2rk1/4bpp1/4p2p/pp1pP2P/3P4/2P2R2/PP1B2P1/2K2R2 w - - 10 26
```

<!-- DIAGRAM_END POS-0036 -->

**EXAMPLE-0035.** This is the final recorded position of Anand–Carlsen, game two, after `25...Kg8`. Replaying the full score establishes that White can claim threefold repetition by declaring the intended move `26. Rg3` through the applicable procedure. The current position itself has not appeared three times; the intended move would recreate an earlier position for the third time. A history-aware check distinguishes those statements. Loading only this FEN supplies neither prior occurrence list.

The historical drawn result is sourced, while the intended-move claim is reconstructed from the saved score. We do not infer the precise words spoken at the board or claim that an actual scoresheet documenting the procedure has been inspected. The example demonstrates why an accurate database annotation should separate result metadata, a legal claim available from the moves, and evidence about the procedure actually used. Detailed tournament handling remains in CH-10-06.

This is a particularly instructive boundary case because the final arrangement contains many legal moves. A drawing claim is not a stalemate and need not be an automatic fivefold-repetition termination. Chapter 2's distinctions between current legal mobility and conditions governing the result remain important even when the source describes the ending informally as a draw by repetition. A record enables precise questions; it should not silently answer questions for which it lacks evidence.

## 3.11 Auditing a corrupted record

When a replay fails, identify the first inconsistent instruction rather than repairing the last visible symptom. Establish the intended starting position and side to move. Check each move against its predecessor. Compare the generated canonical SAN with the supplied token. Then compare the resulting FEN with any diagram. Only after these internal checks should you decide whether a source transcription needs correction.

Different defects require different repairs. In POS-0025, `Nd2` is ambiguous. In the standard initial position, the token `Nf3+` describes a legal knight move with an incorrect check suffix. A permissive parser may accept that token and normalize it to `Nf3`; our audit records the suffix defect separately. A FEN with the wrong active color may remain structurally valid while contradicting the score. A correctly parsed PGN may still name the wrong players. [SRC-0005]

The audit should preserve the original input. Record a proposed correction, the evidence supporting it, and whether the correction is uniquely determined. If two legal repairs fit the supplied information, leave the source uncertain rather than choose the more attractive line. For a historical record, a second independent witness is stronger evidence than an annotator's feeling about how the game ought to have continued.

Software checks must also be described at their actual level. Structural FEN validity does not establish exhaustive retrograde reachability. Parsing establishes that a sequence can be interpreted; strict canonical comparison checks its notation more closely. Legal replay establishes internal chess consistency. Source comparison addresses attribution. Editorial review addresses whether the explanation teaches the intended lesson. Combining these layers is valuable precisely because they are not interchangeable certificates.

## 3.12 Recording your own analysis

For a personal game, retain the factual score before adding analysis. Record your remembered thinking separately from later discoveries, and date engine-assisted additions if any. Store the full history when repetition or rights matter. Assign a diagram to a specific ply rather than to an approximate stage of the game. When you return weeks later, these details let you reconstruct what you knew and what you subsequently learned.

When studying another author's line, test its branch points and critical suffixes. A genuine mistake should be corrected, but uncertainty should be preserved when the evidence does not determine a unique answer. Write a short reason for an alteration rather than leaving only a clean-looking final score. That practice makes correction cumulative instead of allowing successive editors to erase the trail.

The following exercises require both production and diagnosis: write notation, decode a state, compare two rights histories, and locate corruptions. Their purpose is reliable transfer. Once these records can be reconstructed, CH-01-04 can introduce material, mobility and tempo without having its evaluations undermined by uncertainty about which position is being evaluated.

<!-- PROSE_END -->

## 3.13 Exercises

Solutions: [Exercise solutions](#exercise-solutions). Use the current chapter's diagrams and the indicated Chapter 1 positions.

**PUZZLE-0037.** In POS-0025, write SAN for each knight move to d2 and explain why the unqualified token is ambiguous.

**PUZZLE-0038.** In POS-0026, write both rook moves to a2. Why is the starting file insufficient?

**PUZZLE-0039.** In POS-0027, write all three queen moves to c3. Explain why the a1 move needs both file and rank while the others do not.

**PUZZLE-0040.** In POS-0028, give the canonical SAN for the legal knight move to f4. Why is the e2-knight excluded from disambiguation?

**PUZZLE-0041.** In POS-0029, write all four capturing promotions on h8 with the correct check suffixes. Translate the queen promotion into origin–destination coordinate form with a promotion letter.

**PUZZLE-0042.** Reconstruct the position after `1. e4`. Write all six FEN fields and explain why e3 can appear although no en passant capture is legal.

**PUZZLE-0043.** Reconstruct EXAMPLE-0031 and write its FEN without looking at POS-0032. Explain the active color, half-move counter and full-move number.

**PUZZLE-0044.** Compare POS-0004 with POS-0030. Which fields differ after the king-and-bishop return sequence, and which unchanged field is insufficient to preserve castling rights?

**PUZZLE-0045.** Compare POS-0006 with POS-0033. Explain why the restored knight placements do not restore the en passant opportunity.

**PUZZLE-0046.** Interpret EXAMPLE-0036 as two separate move lists. From which exact position does the parenthesized Black move begin?

**PUZZLE-0047.** In POS-0034, explain the starting-file letter in the recorded Black move. State the king and rook destinations after the following two castles.

**PUZZLE-0048.** In POS-0035, explain the recorded knight move and identify the other legal knight candidate to the same destination.

**PUZZLE-0049.** Audit the deliberately defective token `Nf3+` from the standard initial position. Is the underlying move illegal, or is the suffix wrong? Why might a parser fail to flag it?

**PUZZLE-0050.** A copied version of POS-0032 changes only the active-color field from b to w. Explain why it may remain structurally valid yet fail to represent the recorded move sequence. What evidence determines the correction?

**PUZZLE-0051.** Using the full GAME-0005 replay rather than FEN alone, distinguish a present threefold occurrence from a claim based on intending `26. Rg3`. What procedure-related historical fact has not been established?

**PUZZLE-0052.** A record appends the analytical `10...Kc7 11. Bd8#` to GAME-0002 as played moves and changes its date to 1 April 1910 because a source was published that day. Identify both provenance errors and propose a faithful repair.

## Source and evidence notes

The notation baseline is SRC-0002, the PGN specification mirror, §§8.1–8.2 and 16.1, https://www.saremba.de/chessgml/standards/pgn/pgn-complete.htm. Its colophon identifies the underlying text as written in 1994 and the XML tagging as February 2000; the exact revision of the underlying text remains unconfirmed. SRC-0005, https://python-chess.readthedocs.io/en/latest/core.html, documents the parser and board interfaces; actual strictness behavior is tested separately rather than assumed from a successful parse.

SRC-0009 is Mark Crowther, “Anand's turn to steer for a draw in World Chess Championship game 2,” *The Week in Chess*, 10 November 2013, https://theweekinchess.com/chessnews/events/fide-world-chess-championship-anand-carlsen-2013/anands-turn-to-steer-for-a-draw-in-world-chess-championship-game-2. SRC-0010 is Crowther, “Carlsen again fails to cause Anand problems with white in World Championship Game 3,” 12 November 2013, https://theweekinchess.com/chessnews/events/fide-world-chess-championship-anand-carlsen-2013/carlsen-again-fails-to-cause-anand-problems-with-white-in-world-championship-game-3. Both complete mainlines were transcribed without third-party comments or analytical variations. Historical context is additionally corroborated by the official match reporting registered as SRC-0003. All accessed 10 November 2026.

All constructed notation examples are original project arrangements. Source fidelity and notation claims are distinguished in the [Chapter evidence ledger](#chapter-evidence-ledger). No engine evaluation or theoretical opening judgment is asserted.


---

## Exercise solutions

Sixteen original tasks; the key is excluded from narrative word counts. Verify the actual position before judging a notation token.

## PUZZLE-0037

`Nbd2` and `Nfd2` identify the knights from b1 and f1. Both can legally reach d2, so `Nd2` does not identify one action. The starting-file letter is separate from the destination's file letter.

## PUZZLE-0038

`R1a2` and `R3a2`. Both rooks begin on the a-file, so a starting-file letter alone would not distinguish them. Their ranks do. If you wrote a complete origin square, the result may be understandable but is not the minimal canonical SAN used here.

## PUZZLE-0039

`Qa1c3`, `Q3c3`, and `Qcc3`. For the a1-queen, one competitor shares its file and another shares its rank; both origin coordinates are required. For the a3-queen, rank 3 suffices because file a does not; for the c1-queen, file c suffices. Each is a separate legal alternative, not three consecutive moves.

## PUZZLE-0040

`Nf4`, played by the knight on g2. Moving the e2-knight to f4 would expose Ke1 to Re8 and is illegal. Only legal same-type candidates create ambiguity. Do not add an origin letter merely because the pinned knight has the geometric displacement.

## PUZZLE-0041

`gxh8=Q+`, `gxh8=R+`, `gxh8=B`, `gxh8=N`. The queen and rook check Kh1 along the h-file; the bishop and knight do not. Coordinate form for the queen choice is `g7h8q`. All are legal promotions; the exercise asserts check suffixes rather than strategic equivalence or a forced win.

## PUZZLE-0042

```fen
rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1
```

The active side is Black, all potential castling rights survive, and the traditional FEN target records the last two-square advance regardless of whether a capture exists. A pawn move resets the half-move counter; the full-move number has not yet advanced because Black has not moved. A software export using legal-capture-only target semantics may show a dash instead, so record the convention.

## PUZZLE-0043

```fen
rnb1kbnr/ppp1pppp/8/3q4/8/2N5/PPPP1PPP/R1BQKBNR b KQkq - 1 3
```

The knight's third White move leaves Black to play on full move three. The last capture was `2...Qxd5`; the following knight move raises the half-move count to one. Both exchanged pawns are absent. Do not leave Black's queen at d8 or White's knight at b1.

## PUZZLE-0044

The placement field is unchanged. The castling field changes from `KQkq` to `kq`, the half-move count from 4 to 8, and the full-move number from 4 to 6. The active side remains White and the en passant field remains absent. Restored occupancy does not restore White's king rights. The bishop moves used in the replay are legal waiting moves; no strategic recommendation is implied.

## PUZZLE-0045

The placement and active side are restored, but the en passant target changes from d6 to absent. The half-move counter rises to four and the full-move number to five; castling rights stay the same. Only the immediately following White turn after `...d5` allowed that special capture. The knight round trip does not reverse elapsed game history.

## PUZZLE-0046

Mainline: `1. e4 e5 2. Nf3`. Alternative: `1. e4 c5 2. Nf3`. The alternative Black move starts from the position after `1. e4`, replacing `1...e5`. On leaving the parenthesis, restore the mainline position, including Black's pawn on e5. Neither line contains both Black pawn advances.

## PUZZLE-0047

Both Nd7 and Ng8 can reach f6; `13...Ngf6` selects the latter. After `14. O-O-O`, White's king is c1 and a1-rook d1. After `14...O-O`, Black's king is g8 and h8-rook f8. A correct king destination with an unmoved rook is an incorrect reconstruction.

## PUZZLE-0048

`7...Nge7` selects the knight from g8. The knight on c6 can also legally move to e7. The full source score and both legal candidates have been checked. Opening familiarity cannot supply omitted data in a canonical transcription.

## PUZZLE-0049

The underlying knight move g1–f3 is legal, but it does not check the Black king. The canonical token is `Nf3`. A permissive SAN parser may accept the incorrect plus sign while returning that legal move; a strict audit compares the supplied token with SAN generated from the board. This is a notation defect, not an illegal destination.

## PUZZLE-0050

The altered state may satisfy structural checks because neither king is left illegally exposed, yet it contradicts the replay after White's `3. Nc3`. The move history determines that Black moves next. Restore the field to b on that evidence; do not decide by which side seems to have a more attractive plan. Valid-looking data can be the wrong data.

## PUZZLE-0051

With full replay history, the final position is not itself a third occurrence. White's intended `26. Rg3` would produce the third occurrence of another relevant position, allowing the intended-move claim under the cited rules. A FEN-only board cannot establish the earlier occurrences. The exact claim dialogue or an original scoresheet showing the procedure has not been inspected; preserve the historical draw without inventing that evidence.

## PUZZLE-0052

First, the post-resignation moves are analysis, not part of the historical mainline used here. Keep the mainline ending after `10. Bg5+`, and store the two legal mating branches separately. Second, a newspaper publication date is not automatically the playing date. Restore the unknown month/day markers unless a direct source establishes the actual date. Preserve the proposed corrections and their source rationale rather than hiding the original corruption.

## Diagnostic use

Award one practice point for the correct output and one for a correct governing explanation, maximum 32. This is an authorial study rubric. Errors in 37–41 call for notation and legal-candidate practice; 42–45 for full-state reconstruction; 46–48 for branch and authentic-score replay; 49–52 for audit and provenance reasoning. Change the position or data defect before retesting, so recognition of a remembered answer does not masquerade as reliable reconstruction.


---

## Chapter evidence ledger

Run 002 · 10 November 2026. Author self-review; independent review pending.

| Claim | Items | Evidence | Scope |
|---|---|---|---|
| SAN file, rank and full-square disambiguation | POS-0025/0026/0027 | SRC-0002 §8.2.3; generated canonical SAN and rejected ambiguous tokens | Every stated alternative is legal; minimal origin information checked. |
| Only legal candidates cause ambiguity | POS-0028 | e2–f4 illegal; g2–f4 canonical Nf4 | King exposure constrains notation. |
| Promotion notation and suffixes | POS-0029 | Four legal promotion choices, generated SAN | Queen/rook check; bishop/knight do not. No optimal-promotion claim. |
| FEN construction | POS-0031/0032 | SRC-0002 §16.1; full replay and all six fields | Traditional target semantics retained. |
| Same placement, changed rights | POS-0030/0033 compared to POS-0004/0006 | Actual legal round trips; placement equality and rights differences checked | Full-move and half-move counters remain distinct from rights. |
| PGN mainline versus RAV | EXAMPLE-0036; historical GAME-0002 score example | PGN parser plus every branch's legal replay and registry matching | Parenthesis syntax alone does not establish history. |
| Modern authentic notation | GAME-0005/0006; POS-0034/0035 | SRC-0009/0010 complete mainlines and official match-context corroboration | Ngf6/Nge7 require source file; fragment annotations are not full-game serious annotations. |
| Repetition availability at game two endpoint | POS-0036 with full replay | Current threefold false; intended Rg3 produces third occurrence; can-claim true; FEN-only cannot establish it | Historical result sourced; exact claim dialogue/scoresheet procedure not inspected. |
| Permissive parser accepts incorrect check suffix | CHECK with noncanonical_san type | Actual parse of Nf3+ returns legal move whose canonical SAN is Nf3 | Parser acceptance is not strict notation certification. |
| Wrong active color can remain structurally valid | POS-0032 altered active-color test | Structural validity survives deliberate turn corruption | Replay establishes the correction. |

SRC-0002's colophon establishes a 1994 text origin and February 2000 XML conversion, but not a precise underlying revision. Publication-date versus playing-date corruption is diagnosed without inventing a date. Every move line and exercise answer is original project instruction or a factual source-score transcription with original comments. No engine or opening evaluation is asserted.

POS-0037 / EXAMPLE-0037 adds a suffix-disambiguation boundary: Nfd4+ and Nbd4 are both legal, while Nd4+ is ambiguous. A check suffix does not substitute for required starting-file information. This is checked by canonical generation and an actual ambiguity rejection.


## Referenced prerequisite positions

### POS-0004 — A legal kingside castle

White to move. White at the bottom.

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | · | ♝ | ♛ | ♚ | ♝ | · | ♜ |
| 7 | ♟ | ♟ | ♟ | ♟ | · | ♟ | ♟ | ♟ |
| 6 | · | · | ♞ | · | · | ♞ | · | · |
| 5 | · | · | · | · | ♟ | · | · | · |
| 4 | · | · | ♗ | · | ♙ | · | · | · |
| 3 | · | · | · | · | · | ♘ | · | · |
| 2 | ♙ | ♙ | ♙ | ♙ | · | ♙ | ♙ | ♙ |
| 1 | ♖ | ♘ | ♗ | ♕ | ♔ | · | · | ♖ |

```fen
r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4
```

### POS-0006 — En passant is available now

White to move. White at the bottom.

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | ♞ | ♝ | ♛ | ♚ | ♝ | ♞ | ♜ |
| 7 | · | ♟ | ♟ | · | ♟ | ♟ | ♟ | ♟ |
| 6 | ♟ | · | · | · | · | · | · | · |
| 5 | · | · | · | ♟ | ♙ | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | ♙ | ♙ | ♙ | ♙ | · | ♙ | ♙ | ♙ |
| 1 | ♖ | ♘ | ♗ | ♕ | ♔ | ♗ | ♘ | ♖ |

```fen
rnbqkbnr/1pp1pppp/p7/3pP3/8/8/PPPP1PPP/RNBQKBNR w KQkq d6 0 3
```

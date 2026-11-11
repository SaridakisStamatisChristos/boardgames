# Chapter 1 — The Board, the Rules, and the Logic of a Move

**Chapter identifier:** CH-01-01  
**Prerequisites:** None. A physical board is helpful but optional.  
**Learning objectives:** Reconstruct the initial position; identify squares and piece routes; distinguish movement from attack and legal movement; explain check and the special moves; follow a short algebraic score.  
**Reading method:** Use the diagrams before reading their FEN records. The records are supplied for exact reconstruction; memorizing their syntax is not a prerequisite. Solutions follow the exercises in a separate file.

<!-- PROSE_START -->

## 1.1 A game of decisions governed by exact constraints

A chess position presents two different questions. The first is what a player is allowed to do. The second is what a player ought to do. The distinction is foundational. A brilliant plan cannot rescue an illegal move, while a perfectly legal move may lose immediately. Learning chess therefore begins with an exact account of the permitted actions, followed by a habit of examining their consequences. Strategic judgment grows out of this discipline rather than replacing it.

Imagine that you are considering the capture of an undefended rook. Your queen can reach the rook along a clear diagonal, and the exchange appears attractive. Before estimating the gain, however, you must ask whether moving the queen would expose your own king. If it would, the capture is unavailable. If it would not, the capture passes the legality test, but its wisdom remains undecided: perhaps the opponent has a mating reply. Permission, immediate safety, and strategic desirability are three distinct stages of inquiry.

The players command the light and dark armies, conventionally called White and Black regardless of the actual colors of the pieces. White begins, and the players alternate turns. A turn normally changes the location of one piece; castling is the important coordinated exception. Captures remove opposing pieces, and promotion changes the identity of a pawn. There is no general right to pass. These constraints make each decision part of a sequence in which the opponent has an equally real opportunity to act.

The objective is checkmate. A king under attack is in check; a king in check whose side has no legal reply is checkmated. The king is never actually captured in lawful play. This makes chess different from a contest in which victory belongs automatically to the player who collects the most objects. Material is useful because it increases the army's possibilities, but the fate of the king governs the result. A player with an overwhelming material advantage can still lose to mate or allow a draw.

Throughout this book, explanations will distinguish rules, calculations, and heuristics. A rule determines legality or the official result. A calculation establishes what follows from specified moves. A heuristic is a useful guide that remains subject to exceptions. “Do not expose your king to check” expresses a rule. “Develop your pieces early” is a heuristic. “This sequence ends in checkmate” is a concrete claim that requires checking every relevant escape and defense. Keeping these categories separate is the beginning of analytical honesty.

The rules baseline used here is the English FIDE Laws of Chess taking effect on 1 January 2023, inspected for this edition on 10 November 2026. Article references in the source notes identify the provisions underlying the explanations. This chapter teaches ordinary chess from its standard initial position. Tournament claim procedures, clocks, irregularities, and format-specific regulations receive their fuller treatment in Chapter CH-10-06. [SRC-0001]

## 1.2 Reading the board as a coordinate system

The board contains eight rows and eight columns. Set it so that the nearest corner on each player's right is light. From White's perspective, the vertical columns are files labeled from a through h, left to right. The horizontal rows are ranks numbered from one through eight, starting nearest White. A square receives its file letter followed by its rank number. Thus e4 is on the e-file and fourth rank. The labels identify fixed locations; they do not change when the observer sits behind Black.

This last point deserves practice. A beginner who rotates the board mentally may accidentally rename the squares from the new viewpoint. Black's left and right differ from White's, but a8 remains a8. Coordinates function like addresses on a map, not directions given relative to the person holding it. When an annotation says that a rook enters the seventh rank, it refers to a rank with a fixed number unless the author explicitly speaks of the opponent's second rank.

A file connects squares with the same letter. A rank connects squares with the same number. A diagonal connects squares whose file and rank change together by equal steps. The diagonal from a1 to h8 contains eight dark squares. The other long diagonal, from a8 to h1, contains eight light squares. A bishop remains on one square color for its entire life because every diagonal step preserves color. A knight changes square color on every move. These are geometric facts that will later help us reconstruct variations and diagnose impossible descriptions.

The four central squares are d4, e4, d5, and e5. They matter because many routes and pawn contacts intersect there. For now, treat the center as a useful region to identify rather than a command to occupy it immediately. A piece can influence a central square from a distance, and an occupied central square may be vulnerable. Chapters on opening play and positional chess will turn this geography into a more discriminating account of control.

The terms kingside and queenside also describe fixed regions. The kingside includes the e-, f-, g-, and h-files; the queenside includes the a-, b-, c-, and d-files. Their names derive from the initial locations of the kings and queens. If a king later walks to the other side, the file names and regional labels remain unchanged. Stable language makes it possible to compare positions despite extensive movement.

Use a physical board to perform a brief coordinate exercise. Locate c6, h2, a7, and f5 without moving a piece. Then trace the diagonal from c1 toward h6 and the file from d2 to d8. Finally, name the squares between a rook on a1 and a rook on a8. There are six intervening squares, and any occupied one would obstruct an ordinary rook move along that file. Naming routes accurately is more valuable at this stage than learning opening names.

## 1.3 Establishing the initial position

Each army begins with a king, a queen, two rooks, two bishops, two knights, and eight pawns. White's pieces occupy the first two ranks, Black's the seventh and eighth. The rooks begin in the corners. Moving inward along the back rank, the knights stand next to the rooks, then the bishops. The remaining central squares belong to the queen and king. White's queen starts on d1 and king on e1; Black's queen starts on d8 and king on e8. Both queens begin on squares matching their army's color.

<!-- DIAGRAM_START POS-0001 -->

**POS-0001 — Initial position. White to move. White at the bottom.**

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

White: Ke1, Qd1, Ra1, Rh1, Bc1, Bf1, Nb1, Ng1, Pa2, Pb2, Pc2, Pd2, Pe2, Pf2, Pg2, Ph2. Black: Ke8, Qd8, Ra8, Rh8, Bc8, Bf8, Nb8, Ng8, Pa7, Pb7, Pc7, Pd7, Pe7, Pf7, Pg7, Ph7.

```fen
rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1
```

<!-- DIAGRAM_END POS-0001 -->

The diagram is always shown from White's side unless a caption states otherwise. White's pawns occupy a2 through h2, and Black's a7 through h7. Notice the distinction between a piece's color and its square's color. White has one bishop on a light square and one on a dark square; so does Black. Both armies therefore begin with access to both color complexes, although an individual bishop remains restricted to its own.

Before starting a game, check the board orientation, queen squares, king squares, and pawn ranks. This small routine prevents a surprisingly disruptive class of errors. A misplaced queen changes the geometry of the opening, and a board turned incorrectly changes the relationship between printed coordinates and the physical squares. The educational purpose is broader than housekeeping: good chess begins with verifying the position that actually exists.

There are exactly twenty legal first moves from the standard initial position. Each of White's eight pawns can advance either one square or two, and each knight has two available destinations. The other pieces are obstructed by friendly pieces. This count does not mean that the twenty choices are equally promising. It illustrates the difference between enumerating possibilities and evaluating them. The count is small enough to verify by hand, and the project validation also checks it with a legal-move generator.

A common temptation is to explain the initial position through the numerical values of the pieces. Such values will be useful later, but they are estimates of practical power, not part of the movement rules. No rule says that a queen must be exchanged only for nine pawns or that a rook cannot be sacrificed for a bishop. At the beginning, learn what a unit can reach, what obstructs it, and what obligations constrain it. Evaluation has a firmer foundation when geometry comes first.

## 1.4 How the pieces move

A brief reading key will let us use examples immediately. In English algebraic notation, `N` means knight, `B` bishop, `R` rook, `Q` queen, and `K` king; pawn moves omit a piece letter. A destination follows the letter, and `x` indicates a capture. Thus `Nf3` means a knight goes to f3, while `exd5` means the pawn from the e-file captures on d5. A move number introduces White's turn, followed by Black's reply. Section 1.9 develops the complete recording framework.

A rook moves along a rank or file. A bishop moves along a diagonal. A queen combines these routes. These three pieces cannot jump over intervening units. When an opposing piece occupies a reachable destination, a capture removes it and places the moving piece on that square. A friendly piece blocks the route and cannot be captured. Capturing is ordinarily optional: the presence of an available capture does not compel a player to make it.

Consider a rook on a1 and a friendly pawn on a2. The rook cannot travel to a3, even though the destination is empty, because the pawn obstructs the route. If the pawn later moves to a4, the rook can reach a2 or a3 but still cannot pass a4. If an enemy piece occupies a3 and a2 is empty, the rook can capture on a3, ending its move there. A capture does not grant permission to continue beyond the captured piece in the same turn.

The knight uses a different geometry. Its destination lies two files and one rank away, or one file and two ranks away. The familiar description of an L is a mnemonic for this displacement, not a path that must be clear. Intervening pieces do not obstruct the knight. From g1 in the initial position it can reach f3 or h3. The geometrically possible square e2 is occupied by a friendly pawn, so it is unavailable. The knight jumps over obstacles, but it still cannot land on a friendly unit.

The king normally moves one square in any direction. Its restricted range does not make it unimportant; its safety determines whether other moves are legal. A king cannot move to an attacked square, even to capture an enemy piece. An undefended-looking unit beside the king may therefore be untouchable because another enemy unit protects it. The two kings cannot stand on neighboring squares: each would attack the other's location. Castling, discussed below, is the king's exceptional coordinated move.

Pawns require special attention because their movement and attack patterns differ. A White pawn advances toward higher rank numbers; a Black pawn advances toward lower ones. An ordinary advance is one square along the file into an empty square. From its starting rank, a pawn that has not moved can instead advance two squares if both the intermediate and destination squares are empty. The two-square option belongs to that pawn's first move; a pawn cannot save it for later after making a one-square advance.

A pawn captures one square diagonally forward. A White pawn on e4 attacks d5 and f5, while a Black pawn on e5 attacks d4 and f4. A pawn does not capture straight ahead and does not ordinarily move diagonally into an empty square. Consequently, a piece directly in front of a pawn can block it without being capturable by that pawn. The exceptional empty-square capture, en passant, has a precise history-dependent condition and should be learned as a separate rule.

Pawn asymmetry creates lasting consequences. A rook can often return along a file it previously used, but a pawn cannot retreat to repair a careless advance. A pawn move may open a bishop's diagonal while surrendering control of other squares. This is our first encounter with an irreversible decision. The immediate question remains legality, yet the movement rule already explains why pawn structure will become a central subject of strategic study.

### Worked example: opening a route without capturing

**EXAMPLE-0001.** Begin from POS-0001 and play:

```pgn
1. e4 e5 2. Nf3 Nc6 *
```

<!-- DIAGRAM_START POS-0002 -->

**POS-0002 — After 1.e4 e5 2.Nf3 Nc6. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | · | ♝ | ♛ | ♚ | ♝ | ♞ | ♜ |
| 7 | ♟ | ♟ | ♟ | ♟ | · | ♟ | ♟ | ♟ |
| 6 | · | · | ♞ | · | · | · | · | · |
| 5 | · | · | · | · | ♟ | · | · | · |
| 4 | · | · | · | · | ♙ | · | · | · |
| 3 | · | · | · | · | · | ♘ | · | · |
| 2 | ♙ | ♙ | ♙ | ♙ | · | ♙ | ♙ | ♙ |
| 1 | ♖ | ♘ | ♗ | ♕ | ♔ | ♗ | · | ♖ |

White: Ke1, Qd1, Ra1, Rh1, Bc1, Bf1, Nb1, Nf3, Pa2, Pb2, Pc2, Pd2, Pf2, Pg2, Ph2, Pe4. Black: Ke8, Qd8, Ra8, Rh8, Bc8, Bf8, Nc6, Ng8, Pe5, Pa7, Pb7, Pc7, Pd7, Pf7, Pg7, Ph7.

```fen
r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3
```

<!-- DIAGRAM_END POS-0002 -->

Both sides have advanced an e-pawn two squares. White's knight has developed from g1 to f3, and Black's from b8 to c6. Each move is legal, but the position now offers different possibilities from the starting position. White's f1-bishop has access along the diagonal through e2, and the queen has access through e2 toward f3, although White's own knight currently occupies f3. A route can become partly available without becoming completely open.

The knight on f3 attacks Black's pawn on e5. Black's knight on c6 protects that pawn by attacking e5 in turn. This relationship invites calculation rather than an automatic capture. The learner should see both the target and its defender before trying to calculate an exchange. The same geometry will later support more complex decisions about pinned defenders and intermediate moves.

### Worked example: a capture changes the routes

**EXAMPLE-0002.** Begin from POS-0001 and play:

```pgn
1. e4 d5 2. exd5 Qxd5 3. Nc3 *
```

White first clears e2 and places a pawn on e4. Black places a pawn on d5, where it is diagonally ahead of White's e-pawn. The capture on the second move transfers White's pawn to d5 and removes Black's d-pawn. Black's queen then travels from d8 through the now-empty d7 and d6 squares to capture that pawn. Finally, White's knight moves from b1 to c3, where it attacks d5. The knight does not need the c-pawn to move first because it jumps over intervening pieces.

The sequence illustrates a useful method of board updating. After each move, identify the emptied square, the occupied square, and any removed piece. Then inspect the newly opened lines. A reader who merely remembers that “a capture happened in the center” may leave a nonexistent pawn on d7 or imagine the queen still on d8. Accurate calculation requires the updated position, not a vague picture of the original one.

## 1.5 Movement, attack, and legality

A piece's movement pattern does not by itself determine whether a proposed move is legal. The king-safety condition applies to the resulting position. Moving a rook sideways may obey rook geometry yet expose its king to a rook behind it. Likewise, capturing an attacking piece may fail if a second attack remains. The correct question is whether, after the entire proposed move is carried out, your own king is free from attack.

<!-- DIAGRAM_START POS-0003 -->

**POS-0003 — Absolute pin on the e-file. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | ♜ | · | · | ♚ |
| 7 | · | · | · | · | · | · | · | · |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | ♖ | · | · | · |
| 1 | · | · | · | · | ♔ | · | · | · |

White: Ke1, Re2. Black: Kh8, Re8.

```fen
4r2k/8/8/8/8/8/4R3/4K3 w - - 0 1
```

<!-- DIAGRAM_END POS-0003 -->

In POS-0003, White has a king on e1 and rook on e2; Black has a rook on e8 and king on h8. The White rook blocks the e-file. The proposed sideways move from e2 to d2 would expose the White king to the Black rook and is illegal. This relationship is an absolute pin: the pinned piece cannot leave the line in a way that exposes its king. The term describes a legal constraint, not merely an opponent's threat to win material.

**EXAMPLE-0003.** White can, however, play `1. Re3`. The rook moves along the same file and continues to shield the king. A pinned unit is therefore not necessarily immobile. The precise restriction concerns the king's safety after the move. In later tactical chapters, we will distinguish absolute pins from relative pins, where moving a unit is legal but may expose something valuable. Here the boundary case is enough to disprove the beginner's shortcut that every pinned piece is unable to move.

Attack also differs from legal mobility in a subtle way. For king-safety purposes, a piece can attack a square even when moving there would expose its own king. Thus one cannot justify a king move onto an attacked square by arguing that the attacking piece is pinned. The FIDE definition explicitly preserves these attacks. This distinction is particularly important in king captures, adjacent-king reasoning, and castling. We will return to concrete pinned-defender examples after the basic legal framework is secure. [SRC-0001, Arts. 3.1.3 and 3.9]

The word defended is commonly used when a friendly unit attacks the square occupied by another friendly unit. In ordinary movement, the defender cannot move onto its own piece. The useful idea is conditional: if an opponent captures that piece, the defender may then be able to recapture. Whether it actually can recapture still depends on legality. A pinned defender, a second check, or a newly opened line may change the answer. The number of apparent defenders is therefore a starting point for calculation, not a verdict.

## 1.6 Responding to check and proving mate

When your king is in check, every legal reply must remove that check. Three broad mechanisms are available: move the king to safety, capture the checking piece, or block its line of attack. Not every mechanism exists in every position. A knight's check cannot be blocked because the knight does not attack along an intervening line. A nearby sliding piece may leave no intervening square. A proposed capture may expose a second attack. Classifying the mechanisms helps you search; examining the resulting board determines whether a reply works.

<!-- DIAGRAM_START POS-0012 -->

**POS-0012 — Answering a rook check. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | ♜ | · | · | ♚ |
| 7 | · | · | · | · | · | · | · | · |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | · |
| 1 | · | · | · | · | ♔ | ♗ | · | · |

White: Ke1, Bf1. Black: Kh8, Re8.

```fen
4r2k/8/8/8/8/8/8/4KB2 w - - 0 1
```

<!-- DIAGRAM_END POS-0012 -->

**EXAMPLE-0004.** The Black rook on e8 checks the White king on e1. White's bishop on f1 can answer with `1. Be2`, occupying the rook's line. By contrast, moving that bishop from f1 to d3 would leave the e-file open and would not answer the check. The difference is not that one bishop move looks more defensive. One changes the attacking line in the necessary way; the other does not. A legal-move generator can verify this distinction, but the human explanation should remain visible.

To establish checkmate, start with check and then eliminate every legal reply. Do not merely count nearby defenders or announce that the king is “surrounded.” The checking piece might be capturable by a distant unit; an interposition might be available; the king might escape by capturing a supposedly protected piece whose defender is constrained. A mate claim is a small proof about the complete legal reply set. This habit will remain valuable even in the most complicated combinations.

<!-- DIAGRAM_START POS-0009 -->

**POS-0009 — Black is checkmated. Black to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | · | · | · | ♚ |
| 7 | · | · | · | · | · | · | ♕ | · |
| 6 | · | · | · | · | · | ♔ | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | · |
| 1 | · | · | · | · | · | · | · | · |

White: Kf6, Qg7. Black: Kh8.

```fen
7k/6Q1/5K2/8/8/8/8/8 b - - 0 1
```

<!-- DIAGRAM_END POS-0009 -->

Here Black's king on h8 is checked by the White queen on g7. The king's possible neighboring board squares are g8, g7, and h7. The queen controls g8 and h7, while the White king on f6 protects g7. Black has no other unit to capture the queen or block the diagonal, and there is no intervening square between g7 and h8. Black is checkmated. The explanation accounts for all responses rather than relying on the queen's intimidating proximity.

A different lesson follows from this proof. White's king contributes to the mate by protecting the queen, even though it does not itself give check. Coordination often consists of making another piece's action possible. A unit can play a decisive role without making the final move or capturing anything. The elementary geometry of this position anticipates a central strategic theme: effective power depends on relationships among pieces.

## 1.7 Three special mechanisms: castling, en passant, and promotion

### Castling as a history-dependent move

In standard chess, White's kingside castling moves the king from e1 to g1 and the rook from h1 to f1. Queenside castling moves the king from e1 to c1 and rook from a1 to d1. Black uses the corresponding eighth-rank squares. Each coordinated action counts as one move. The conventional notation is `O-O` or `O-O-O`, using the letter O. These destinations belong to standard chess; Chess960 requires a separate account.

Castling depends on both history and the current board. The king must not previously have moved, and the chosen rook must not previously have moved. Returning them to their original squares does not restore the lost right. The squares between them must be empty. The king must not begin in check, cross an attacked square, or finish on an attacked square. A rook's being attacked does not by itself forbid castling. Nor must every square crossed by the rook be free from enemy attack: the protected-route condition concerns the king.

<!-- DIAGRAM_START POS-0004 -->

**POS-0004 — A legal kingside castle. White to move. White at the bottom.**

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
r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4
```

<!-- DIAGRAM_END POS-0004 -->

**EXAMPLE-0005.** This position arises after `1. e4 e5 2. Nf3 Nc6 3. Bc4 Nf6`. White's bishop and knight have vacated f1 and g1; the king and h1-rook retain their rights. White can play `4. O-O`. Examine the king's starting, transit, and destination squares rather than merely noticing that two pieces have moved out of the way. Clearing the route is necessary, but route clearance alone is insufficient.

<!-- DIAGRAM_START POS-0005 -->

**POS-0005 — Castling through an attacked f1. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | · | · | ♚ | · |
| 7 | · | · | · | · | · | · | · | · |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | ♝ | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | · |
| 1 | · | · | · | · | ♔ | · | · | ♖ |

White: Ke1, Rh1. Black: Kg8, Bc4.

```fen
6k1/8/8/8/2b5/8/8/4K2R w K - 0 1
```

<!-- DIAGRAM_END POS-0005 -->

In this constructed contrast, White retains the kingside right and the intervening squares are empty, but Black's bishop on c4 attacks f1 along d3 and e2. White cannot castle across f1. The king is not presently in check on e1; the move fails because the transit square is attacked. The example separates three questions often collapsed into one: whether castling rights survive, whether the route is clear, and whether the king's route is safe.

Castling can be strategically sensible because it often shelters the king and brings a rook toward central files. Those are reasons to consider it, not obligations. A castled king may come under a pawn storm, and an uncastled king may be safe in an ending after queens disappear. Our present task is to recognize when the move exists. Later chapters will assess whether exercising the right improves the position.

### En passant and the importance of the last move

<!-- DIAGRAM_START POS-0006 -->

**POS-0006 — En passant is available now. White to move. White at the bottom.**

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
rnbqkbnr/1pp1pppp/p7/3pP3/8/8/PPPP1PPP/RNBQKBNR w KQkq d6 0 3
```

<!-- DIAGRAM_END POS-0006 -->

**EXAMPLE-0006.** The position follows `1. e4 a6 2. e5 d5`. Black's d-pawn has just advanced two squares to stand beside White's pawn on e5. White may capture it as though it had advanced only to d6: `3. exd6`. White's pawn lands on d6, and Black's pawn disappears from d5. This is en passant. Its distinctive feature is that the captured pawn is removed from a different square from the capturer's destination.

**EXAMPLE-0012.** The opportunity exists only on the immediately following move. If White chooses something else, the right to make that particular capture expires. For example, after `3. Nf3 a5`, White cannot later capture the pawn on d5 en passant. The pawns' visible arrangement can look almost unchanged while a legal possibility has vanished. The board diagram alone therefore does not always specify the full state of the game; recent history can matter.

<!-- DIAGRAM_START POS-0007 -->

**POS-0007 — En passant would expose the king. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♚ | · | · | · | · | · | · | · |
| 7 | · | · | · | · | · | · | · | · |
| 6 | · | · | · | · | · | · | · | · |
| 5 | · | · | · | · | ♔ | ♙ | ♟ | ♜ |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | · |
| 1 | · | · | · | · | · | · | · | · |

White: Ke5, Pf5. Black: Ka8, Rh5, Pg5.

```fen
k7/8/8/4KPpr/8/8/8/8 w - g6 0 2
```

<!-- DIAGRAM_END POS-0007 -->

This constructed position sharpens the point. Black has just played the pawn from g7 to g5. White's pawn on f5 has the geometric opportunity to capture en passant on g6. However, carrying out that capture would remove both the White pawn from f5 and Black pawn from g5. Black's rook on h5 would then attack White's king on e5 along the opened fifth rank. The capture is illegal because it exposes White's king. A special movement rule never overrides the ordinary king-safety requirement.

This is also an excellent visualization exercise. If you move only the White pawn in your imagination and forget to remove the Black pawn, you will falsely believe that the rook remains blocked. Special moves should be represented as complete board transformations. Castling changes two piece locations; en passant changes two occupied squares and a destination; promotion changes a unit's identity. The more exact mental representation prevents errors that a slogan about “checking king safety” cannot repair by itself.

### Promotion and the danger of automatic choices

When a pawn reaches the farthest rank, it must become a queen, rook, bishop, or knight of the same color as part of that move. It cannot remain a pawn or become a king. The choice does not depend on which pieces have previously been captured. An army can therefore have more than one queen. The new piece's effect is immediate: a checking promotion must receive the same attention as any other check.

<!-- DIAGRAM_START POS-0008 -->

**POS-0008 — Promotion can cause stalemate. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | · | · | · | · | · | · | · | · |
| 7 | ♚ | · | ♙ | · | · | · | · | · |
| 6 | · | · | ♔ | · | · | · | · | · |
| 5 | · | · | · | · | · | · | · | · |
| 4 | · | · | · | · | · | · | · | · |
| 3 | · | · | · | · | · | · | · | · |
| 2 | · | · | · | · | · | · | · | · |
| 1 | · | · | · | · | · | · | · | · |

White: Kc6, Pc7. Black: Ka7.

```fen
8/k1P5/2K5/8/8/8/8/8 w - - 0 1
```

<!-- DIAGRAM_END POS-0008 -->

**EXAMPLE-0007.** White can promote with `1. c8=Q`, but the resulting position is stalemate. Black's king on a7 is not in check. The queen on c8 controls a8, b8, b7, and a6; White's king on c6 controls b6 and also b7. These cover every destination available to the Black king. With no other Black unit to move, the game is drawn immediately. Having more material does not change that result.

**EXAMPLE-0008.** Promoting to a rook with `1. c8=R` avoids this immediate stalemate because a6 remains available. This statement is deliberately narrower than a claim about the fastest win or an exact tablebase distance. We have established a difference in immediate legal outcomes, not supplied an engine evaluation of every continuation. The instructional lesson is already decisive: queen promotion is a candidate to assess, not an automatic command. Later endgame chapters will examine winning conversion and underpromotion in greater depth.

## 1.8 How games end, and what a diagram cannot tell you

Compare the mating position above with the following one.

<!-- DIAGRAM_START POS-0010 -->

**POS-0010 — Black is stalemated. Black to move. White at the bottom.**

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

White: Kf7, Qg6. Black: Kh8.

```fen
7k/5K2/6Q1/8/8/8/8/8 b - - 0 1
```

<!-- DIAGRAM_END POS-0010 -->

Black again has no legal move, but the king on h8 is not in check. White's queen on g6 attacks g8 along the g-file and h7 along a diagonal; White's king on f7 also controls g8 and g7. None of that attacks h8 itself. The position is stalemate, which is a draw. Checkmate and stalemate share the absence of legal moves but differ in whether the king is attacked. That single distinction changes the result completely.

A dead position is another kind of immediate draw: neither player can checkmate the other through any possible legal continuation. King against king is the clearest example. This definition concerns possibility, not whether competent defense would prevent a win. A position can be theoretically drawn while still permitting a player to blunder into mate. Such a position is not dead merely because accurate play would draw. Likewise, a short list of material combinations should not be substituted for the general rule.

Draws can also arise by agreement and through rules concerning repetition or extended play without pawn moves or captures. At this stage, remember the distinction between a claim and an automatic termination. Under the cited FIDE baseline, threefold repetition and the fifty-move condition involve valid claims, whereas fivefold repetition and the seventy-five-move condition produce automatic draws, with checkmate taking precedence over the latter condition on the final move. Full claim procedures belong to CH-10-06; casual or online interfaces may implement the user interaction differently.

Repetition concerns a position with the same player to move and the same relevant possibilities, not merely a photograph of the pieces. Lost castling rights and an available legal en passant capture can distinguish arrangements that otherwise look identical. A FEN record captures several important state fields, but a single FEN does not contain the entire repetition history. A reader who confuses board occupancy with full game state will misunderstand both practical claims and computer analysis.

Players may also resign. In ordinary practice this concedes a lost game, but the FIDE baseline contains a boundary case: if the opponent cannot possibly deliver checkmate through any legal continuation, the resignation results in a draw. The same concern about possible mate matters in the clock rules. These exceptions need not dominate a beginner's first game, but they illustrate why a publication should cite exact rules rather than present every familiar tournament slogan as unconditional.

## 1.9 Learning to read a score

This book uses English standard algebraic notation for displayed moves. The piece letters are K for king, Q for queen, R for rook, B for bishop, and N for knight. A pawn move has no leading piece letter. Thus `Nf3` identifies a knight move to f3, while `e4` identifies a pawn move to e4. An `x` indicates a capture, a plus sign check, and a hash sign checkmate. The context of the position determines the starting square. [SRC-0002]

When more than one piece of the same type can legally reach the destination, the notation adds the necessary starting-file or starting-rank information, or both. The full convention will be practiced in CH-01-03. For now, understand why the extra information exists: a recorded move must identify one legal action rather than leave the reader to guess. A well-written score can be reconstructed without the author standing beside the board.

Move numbers normally group White's turn and Black's reply. In `1. e4 e5 2. Nf3 Nc6`, White advances the e-pawn, Black advances the e-pawn, White develops the g1-knight, and Black develops the b8-knight. If a passage begins with Black's move, an ellipsis marks that fact, as in `2...Nc6`. A full move contains a turn by each side; a single player's turn is often called a half-move or ply. Confusing them can double an apparent variation's length.

A variation is an alternative sequence, not another continuation played simultaneously. Suppose the text gives `1. e4 e5` and then discusses `1...c5` as an alternative. Return to the position after White's first move before playing the alternative Black reply. Do not place a Black pawn on both e5 and c5. This sounds elementary, but long annotations repeatedly require returning to the correct branch point. Careful readers learn to ask exactly which position a parenthesis changes.

Question marks and exclamation marks express an annotator's judgment. They do not change legality. A question mark usually marks a mistake; an exclamation mark usually praises a move. Such symbols require reasons. A move can deserve criticism because it permits a forced mate, because it loses material, or because it makes a strategic task unnecessarily difficult. Those are different claims with different evidentiary requirements. In this chapter, explanatory sentences do more teaching than decorative punctuation.

FEN, or Forsyth–Edwards Notation, records a position in six fields. These specify piece placement, the side to move, castling availability, an en passant target field, a half-move counter, and a full-move number. In the placement field, capital letters identify White and lower-case letters Black; digits count consecutive empty squares within a rank. Ranks are written from eighth to first. The initial position's FEN beneath POS-0001 can therefore be used to reconstruct the diagram exactly. [SRC-0002, §16.1]

FEN is supplied here as an accessibility and verification aid, not a memory test. You can study the diagram, read the plain-language piece list, or paste the FEN into a compatible board editor. The project's export preserves the traditional en passant target after a two-square pawn advance even when no legal capture exists; software may instead suppress such a target by default. That difference must not be mistaken for a different board arrangement. Checking conventions is part of checking data.

PGN, or Portable Game Notation, combines game-identifying information with a move score. A file can state the players, event, date, result, and annotations. Legal reconstruction checks whether the moves work on the board. Historical verification asks whether those players actually played that score at the stated event. The two tasks are independent. A fabricated game can be entirely legal, and an authentic game can be entered with a typographical error. Our project records both dimensions separately.

## 1.10 An authentic fragment: rules inside a world championship

The following opening was played by Magnus Carlsen against Viswanathan Anand in the first game of their 2013 world championship match, in Chennai on 9 November. The game was drawn. The contemporary tournament report confirms the context, while the contemporary score published by The Week in Chess supplies the moves. The observations below are original annotations written for this chapter; they do not reproduce that report's strategic commentary. [SRC-0003; SRC-0004]

**GAME-0001 / EXAMPLE-0011.** Play only the following opening segment for now:

```pgn
1. Nf3 d5 2. g3 g6 3. Bg2 Bg7 4. d4 c6 5. O-O Nf6 6. b3 O-O *
```

Carlsen's first move demonstrates that a pawn need not move before a knight develops. The knight reaches f3 from g1 by jumping; it immediately attacks d4 and e5. Anand's pawn move occupies d5 and affects c4 and e4. These statements describe board relationships, not a proof that either opening choice is uniquely best. Learning to distinguish a move's observable effects from an overall evaluation allows a beginner to annotate honestly from the beginning.

White's second move clears g2 for the bishop, and the bishop uses that square on the third move. The pawn has opened a route that was initially blocked. Black creates the corresponding route on the other side. On the fourth move, White advances the d-pawn two squares; Black advances the c-pawn one. Two different pawn moves can serve different purposes, and their effect on piece routes must be examined rather than inferred from superficial symmetry.

White castles on the fifth move. The g1-knight and f1-bishop have already vacated the king's route. Neither the king nor the h1-rook has moved, and the attack conditions permit castling. Black cannot yet castle on the fourth move because the knight remains on g8, occupying the king's destination. After developing that knight, Black can castle on the sixth move. The example connects piece development to a concrete change in legal possibilities.

<!-- DIAGRAM_START POS-0011 -->

**POS-0011 — Carlsen-Anand after 6...O-O. White to move. White at the bottom.**

| Rank / file | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 | ♜ | ♞ | ♝ | ♛ | · | ♜ | ♚ | · |
| 7 | ♟ | ♟ | · | · | ♟ | ♟ | ♝ | ♟ |
| 6 | · | · | ♟ | · | · | ♞ | ♟ | · |
| 5 | · | · | · | ♟ | · | · | · | · |
| 4 | · | · | · | ♙ | · | · | · | · |
| 3 | · | ♙ | · | · | · | ♘ | ♙ | · |
| 2 | ♙ | · | ♙ | · | ♙ | ♙ | ♗ | ♙ |
| 1 | ♖ | ♘ | ♗ | ♕ | · | ♖ | ♔ | · |

White: Kg1, Qd1, Ra1, Rf1, Bc1, Bg2, Nb1, Nf3, Pa2, Pc2, Pe2, Pf2, Ph2, Pb3, Pg3, Pd4. Black: Kg8, Qd8, Ra8, Rf8, Bg7, Bc8, Nf6, Nb8, Pd5, Pc6, Pg6, Pa7, Pb7, Pe7, Pf7, Ph7.

```fen
rnbq1rk1/pp2ppbp/2p2np1/3p4/3P4/1P3NP1/P1P1PPBP/RNBQ1RK1 w - - 1 7
```

<!-- DIAGRAM_END POS-0011 -->

Notice the rook placements after both castles: White's rook is on f1 and Black's on f8. It is easy to move the kings correctly and forget the rooks during a mental replay. The game score contains a special-move symbol, but the board transformation contains two relocated units. Reconstructing that transformation reliably is a more important accomplishment here than memorizing the opening's classification.

The full verified score is preserved with the project, but only this fragment receives beginner-level annotation in the present chapter. We do not infer a forced draw from the opening or claim that twelve plies explain the eventual result. A fragment is useful when it illustrates a defined relationship. Its limits should remain as explicit as its lessons. Later chapters can revisit the same game under a different question without counting it as a newly discovered historical record.

## 1.11 A small mating experiment and its defensive alternative

**EXAMPLE-0009.** Return to the initial position and play:

```pgn
1. e4 e5 2. Bc4 Nc6 3. Qh5 Nf6 4. Qxf7# 1-0
```

This is a constructed teaching sequence, not a claim about a particular historical game. White's bishop on c4 attacks f7 along d5 and e6. The queen travels from d1 to h5 after the e-pawn clears the diagonal, then captures on f7. At the final position the queen checks the Black king on e8 and is protected by the bishop. The king cannot capture the queen, and its other possible responses are unavailable. The legal-move check confirms checkmate rather than merely a strong attack.

Why does Black's developing move fail? The knight from g8 to f6 attacks the queen on h5, but it does not remove White's immediate mating possibility. Attacking an enemy piece is useful only if the opponent must respect that threat. A stronger immediate threat may permit the opponent to ignore it. This elementary example introduces a principle that will recur throughout the book: threats must be ordered by their actual consequences and timing.

**EXAMPLE-0010.** At the position after White's queen reaches h5, Black can instead play `3...g6`, and one legal continuation is `4. Qf3 Nf6`. The pawn attacks the queen on h5 and interrupts the queen's route toward f7. White must make a new decision. This is a defensive alternative, not an engine-certified claim that the move is Black's uniquely best choice or that every subsequent position is equal. The immediate mate shown in the previous line no longer follows by the same move.

The comparison also warns against learning chess as a collection of traps. A trap line demonstrates what happens against a particular error. It does not establish what happens against all defenses. A sound opening argument must consider the opponent's strongest resources, while a beginner's trap often depends on cooperation. Study the mechanism so that you can recognize and prevent it; do not expect every opponent to repeat the losing sequence.

## 1.12 A first method for making a move

Before choosing a move, establish whose turn it is and whether that king is in check. If there is check, identify replies that actually remove it. If there is no check, consider a few purposeful candidates and ask what each changes. Start with immediate attacks on kings and loose pieces, because these can make an attractive plan irrelevant. At this stage, one accurate reply is more useful than five moves of imagined cooperation.

For each candidate, update the board in a fixed order. Identify the origin square, destination square, and captured unit if any. Account for all parts of a special move. Then inspect attacks on your king and direct threats to your pieces. Finally ask what the opponent would most like to do. This routine is an authorial teaching method, not a claim about the exact mental process used by every strong player. Its value lies in making errors visible and correctable.

Practice should alternate execution and explanation. Play a short legal sequence, reset it, and explain why each move is legal without touching the pieces. Then ask someone else to change one detail: a blocking pawn, the side to move, or a king's location. Reassess rather than repeating the remembered answer. Transfer occurs when you can explain how the changed condition affects the decision, not merely recognize a diagram you have seen before.

The exercises that follow test different kinds of understanding. Some ask for a fact, such as a square name. Others require a legal-move argument or a counterexample. Write a reason with every answer. If the move is illegal, identify the violated condition; if the position is mate, account for the replies; if a promotion is chosen, inspect the opponent's next turn. These explanations will tell you which part of your understanding needs repair.

The chapter's central habit is exact reconstruction. Know where the units are, know whose turn it is, know which rights remain, and judge a proposed move on the resulting board. Chapter CH-01-02 develops this foundation into systematic checkmate and escape-square analysis. Chapter CH-01-03 then expands the recording tools, so that complex instruction can remain precise without overwhelming the new player at the outset.

<!-- PROSE_END -->

## 1.13 Graded exercises

The puzzles are original instructional tasks. Use the named positions above; full FENs and diagrams are indexed in the project. Each identifier denotes one exercise even when the prompt asks for an explanation and a move. Solutions: [Exercise solutions](#exercise-solutions).

### Foundation: board and movement

**PUZZLE-0001.** From White's perspective, name the near right corner square and its color. Does its name change when Black looks at it?

**PUZZLE-0002.** Reconstruct POS-0001 without looking. Give the four king and queen squares, then check your setup against the diagram.

**PUZZLE-0003.** In POS-0001, list every destination available to the White knights. Explain why a geometrically reachable square occupied by a friendly pawn is unavailable.

**PUZZLE-0004.** In POS-0001, explain the count of twenty legal moves. Why can neither bishop move yet?

**PUZZLE-0005.** A White pawn stands on e4 and a Black pawn on e5. Which two squares does each pawn attack? Can either capture the other immediately? Treat this as a local movement question, not a complete game position.

**PUZZLE-0006.** Reconstruct EXAMPLE-0002. Identify the location of Black's queen and White's b1-knight after the final move, and name the new attack.

### Application: legality and special moves

**PUZZLE-0007.** In POS-0003, compare moving the White rook to d2 with moving it to e3. Give the king-safety reason for your answer.

**PUZZLE-0008.** In POS-0012, find a bishop move that answers check. Explain why moving the bishop to d3 fails.

**PUZZLE-0009.** In POS-0004, is kingside castling legal? State the resulting king and rook squares and identify the conditions you checked.

**PUZZLE-0010.** In POS-0005, why is kingside castling illegal despite an empty route and retained rights?

**PUZZLE-0011.** In POS-0006, make the available en passant capture. Name the destination and the square from which the captured pawn is removed.

**PUZZLE-0012.** In POS-0007, explain why the apparent en passant capture is illegal. Which two departing pawns open which attacking line?

### Analysis and transfer

**PUZZLE-0013.** In POS-0008, compare queen and rook promotion. What immediate result follows from each? Do not claim a tablebase distance or a forced win that has not been demonstrated.

**PUZZLE-0014.** Compare POS-0009 and POS-0010. For each, give the side to move, whether its king is in check, whether a legal move exists, and the result.

**PUZZLE-0015.** Replay the Carlsen–Anand fragment without reading its diagram. Explain why White can castle on move five but Black must first move the g8-knight.

**PUZZLE-0016.** Replay EXAMPLE-0009 and show why the final move is mate. Then return to the correct branch point and play EXAMPLE-0010. Explain what the defensive pawn move changes.

**PUZZLE-0017.** Construct a verbal counterexample to “a pinned piece cannot move” using POS-0003. Which narrower statement is correct?

**PUZZLE-0018.** Explain why a diagram of piece placement alone may not determine whether castling or en passant is legal. Does one FEN contain the full repetition history?

## Source and verification notes

- **SRC-0001:** FIDE, *Laws of Chess taking effect from 1 January 2023*, English authentic text; Articles 1–5, 6.9, 9.2–9.6 and Appendix C. https://handbook.fide.com/chapter/E012023. Accessed 10 November 2026. This chapter identifies that edition; it does not purport to reproduce all tournament procedures.
- **SRC-0002:** Steven J. Edwards, coordinator, *Portable Game Notation Specification and Implementation Guide*, archival specification, §§8.2.3 and 16.1. https://www.saremba.de/chessgml/standards/pgn/pgn-complete.htm. Accessed 10 November 2026. Hosting provenance and exact document revision date remain a bibliographic follow-up; no revision date is invented.
- **SRC-0003:** FIDE / official Chennai event site, “Carlsen and Anand draw first game,” dated 9 November in the 2013 event context. https://chennai2013.fide.com/carlsen-and-anand-draw-first-game/. Corroborated by FIDE's match report: https://old.fide.com/component/content/article/1-fide-news/7539-fide-world-championship-2013.html. Accessed 10 November 2026. Used for players, event context, opening move and drawn result; not a complete-score source.
- **SRC-0004:** Mark Crowther, “Low key draw in first game of the World Chess Championship 2013,” *The Week in Chess*, 9 November 2013, game notes and displayed score. https://theweekinchess.com/chessnews/events/fide-world-chess-championship-anand-carlsen-2013/low-key-draw-in-first-game-of-the-world-chess-championship-2013. Accessed 10 November 2026. Full 32-ply mainline transcribed; third-party annotations and variations not copied.

Claim categories: movement and outcomes are rules-based; terminal examples are checked by complete legal-reply enumeration; comments on development and thought habits are authorial pedagogical interpretation. No engine evaluations or tablebase results are claimed. Constructed FENs pass the software's position-validity checks; these checks do not constitute exhaustive retrograde proof that every constructed state is historically reachable. See [validation report](#run-001-validation-report) and [chapter evidence ledger](#chapter-evidence-ledger).


---

## Exercise solutions

These solutions are excluded from the manuscript prose budget. A correct conclusion without its governing reason is incomplete for study purposes. There is no rating or mastery guarantee attached to the scoring suggestions.

## PUZZLE-0001

The square is h1, and it is light. Its name stays h1 from Black's viewpoint. If you renamed it after changing seats, you treated coordinates as personal directions. Reset the board and name the four corner squares from both sides before continuing. The point is to preserve one shared map for both players.

## PUZZLE-0002

White: queen d1, king e1. Black: queen d8, king e8. Both queens occupy squares of their army's color. If the queens were correct but the board's near right corner was dark, the whole setup was still wrong. Verify orientation before locating individual pieces. Full setup: White back rank Ra1, Nb1, Bc1, Qd1, Ke1, Bf1, Ng1, Rh1; Black's corresponding units occupy the eighth rank, and the pawns occupy the second and seventh ranks.

## PUZZLE-0003

The b1-knight can move to a3 or c3; the g1-knight can move to f3 or h3. The knight's ability to jump removes intervening-square obstructions, not destination occupancy restrictions. Friendly pawns on d2 and e2 prevent landings there. If you listed six destinations, you remembered the geometric displacement but omitted the friendly-occupancy condition.

## PUZZLE-0004

There are sixteen pawn advances, two choices for each of eight pawns, and four knight moves. The bishops are blocked by friendly pawns on both outgoing diagonals. The rooks, queen, and king also lack a legal move; castling routes are occupied. If you obtained sixteen, look for jumping pieces. If you counted bishop moves, trace the intermediate and destination squares from the actual initial arrangement.

## PUZZLE-0005

White's e4-pawn attacks d5 and f5. Black's e5-pawn attacks d4 and f4. Neither captures the pawn directly in front of it. Each is blocked from advancing by the other pawn. This local question tests movement geometry only: no claim is made about the legality of some unspecified complete position. A diagram containing just the two pawns would not be a valid complete chess position because it omits the kings.

## PUZZLE-0006

Black's queen stands on d5 and White's knight on c3. The knight attacks the queen. To diagnose a wrong reconstruction, replay the capture and recapture separately: White's e-pawn leaves e4 for d5 and is then removed by the queen. Black's original d-pawn has already been removed. Neither pawn should remain in the final position.

## PUZZLE-0007

The proposed rook move e2–d2 is illegal because it exposes the White king on e1 to the Black rook on e8. `1. Re3` is legal because the rook continues to block the e-file. The important distinction is the resulting king exposure. The word pinned is an explanation of that relationship, not an extra rule prohibiting all movement.

## PUZZLE-0008

`1. Be2` interposes the bishop between the checking rook and king. Moving the bishop f1–d3 leaves the e-file open and is illegal while White is in check. If you selected the latter because the bishop passes through e2, remember that a sliding piece's move ends at its destination: it does not remain on every square it crossed. King moves also exist here, but the prompt specifically requests a bishop reply.

## PUZZLE-0009

Yes. `4. O-O` places White's king on g1 and h1-rook on f1. The relevant pieces have not moved; f1 and g1 are empty; e1, f1, and g1 are not attacked. The replay history establishes the surviving rights. Checking only the emptiness of f1 and g1 would be an incomplete argument, even though it happens to reach the correct conclusion in this position.

## PUZZLE-0010

The Black bishop on c4 attacks f1 through d3 and e2. White cannot castle through that attacked square. The king need not be in check initially for castling to be prohibited. If you looked only at e1 and g1, add the transit square to your inspection routine.

## PUZZLE-0011

`3. exd6` moves the White pawn from e5 to d6 and removes Black's pawn from d5. The history `...d7-d5` supplies the immediate opportunity. The absence of a Black piece on d6 is expected here and does not make the capture invalid. This is the special case to the ordinary rule that the captured unit occupies the destination.

## PUZZLE-0012

The proposed capture f5–g6 would remove White's pawn from f5 and Black's pawn from g5. The Black rook on h5 would then have a clear fifth-rank line to White's king on e5 through g5 and f5. The capture is illegal. If your visualization left the g5-pawn in place, you updated the capturer but forgot the captured pawn's exceptional removal square.

## PUZZLE-0013

`1. c8=Q` immediately stalemates Black: the king on a7 is not checked, but a8, b8, b7, b6, and a6 are unavailable. `1. c8=R` leaves a6 available and therefore does not stalemate. The immediate legal outcomes are all this exercise asks you to establish. Avoid enlarging a correct local observation into an unsupported assertion about optimal conversion or exact distance to mate.

## PUZZLE-0014

Black is to move in both. In POS-0009 Black is in check and has no legal move, so Black is checkmated and White wins. In POS-0010 Black is not in check and has no legal move, so the result is a draw by stalemate. If you got the result right but cannot list the escape squares, repeat the exercise as a proof rather than a pattern-recognition guess.

## PUZZLE-0015

White has moved the g1-knight and f1-bishop by the fifth move, leaving both castling route squares empty. Black's g8-knight still occupies the king's castling destination before `5...Nf6`. After it moves and White plays `6. b3`, Black can castle. The final rook squares are f1 and f8. Check retained rights and attacks as well as route occupancy.

## PUZZLE-0016

After `4. Qxf7#`, the queen on f7 checks the king on e8 and is protected by Bc4. The king cannot capture f7 because the bishop attacks it. Its other neighboring squares are either occupied by friendly pieces or attacked, and Black has no legal capture or interposition that ends the check. The checking line f7–e8 has no intervening square. The validation enumerates zero legal replies. In the alternative `3...g6`, Black's pawn attacks h5 and interrupts the queen's diagonal h5–g6–f7; White retreats to f3 in the illustrative line. Return to the position after `3. Qh5` before testing that alternative.

## PUZZLE-0017

The rook on e2 is pinned to the king on e1 by the rook on e8, yet `1. Re3` is legal. The narrower statement is that the piece cannot make a move that exposes its own king to attack. This formulation applies the king-safety rule directly and remains correct when a pinned piece can move along the pin line or capture the attacker.

## PUZZLE-0018

Castling depends on whether the relevant king and rook have moved previously. En passant depends on the immediately preceding two-square pawn advance and on the legality of the resulting capture. A diagram normally shows neither history. FEN records the relevant current castling and target fields, but not the full sequence needed to establish repetition. If your answer said that FEN records everything, distinguish a current-state record from a game-history record.

## Using the answers diagnostically

Award one study point for a correct conclusion and one for its correct reason, for a maximum of 36. This is an authorial practice rubric, not a validated psychometric assessment. For tasks with several requested facts, require all of them before awarding the conclusion point. Review geometry after errors in 1–6, legality after errors in 7–12, and state/history or terminal-position reasoning after errors in 13–18. Retest with a changed position instead of immediately memorizing the same answer. Proceed to CH-01-02 once you can justify check evasions, castling, and the mate/stalemate distinction without relying on the answer key.


---

## Run 001 validation report

10 November 2026 · python-chess 1.11.2 · Current result: **268 passed, 0 failed, 268 recorded checks.**

## Measured output

| Metric | Actual | Planned book target |
|---|---:|---:|
| Substantive narrative words | 6,005 | 330,000 |
| Draft-complete chapters | 1 | 84 |
| Registered positions | 12 | Not fixed |
| Worked example sequences | 12 | Chapter-level allocations |
| Original exercise prompts and solutions | 18 | 1,560 |
| Historical complete-score records | 1 | 300 primary assignments |
| Annotated opening fragments | 1 | Tracked separately |
| Completed serious full-game annotations | 0 | 300 |

The exact word count excludes headings, diagram metadata, code/moves/FEN, bibliography, prompts, keys and editorial files under the implemented convention. Canonical file: `manuscript/part-01/01-01.md`. Its raw file size or whitespace-token count is not substituted for the prose count.

## Executed checks

The reproducible validator checks all 84 unique chapter IDs, total allocations and default prerequisite order; twelve FEN validity records and side-to-move labels; four replay-derived FENs against their recorded histories; twelve SVGs against regenerated registered boards; twelve positive canonical-SAN example lines; eleven explicit negative/outcome claims; all displayed PGN fenced lines against the registry; every record and variation in three PGN files; the historical game's 32-ply score length and result-token transcription; eighteen unique prompts with solution headings; unresolved template tokens; and existing local Markdown links.

The exercise bank contains eighteen records. Empty conceptual-task mainlines are legal containers for questions, not evidence of eighteen chess games. The annotated-game file and master-game file contain duplicate copies of GAME-0001, counted once. The historical draw is sourced metadata: a nonterminal final board does not independently prove agreement or the historical result.

Raw machine detail is in `check_results.json`, `counts.json`, `claims.json`, `positions.json` and `examples.json`. Reproduce with `python tools/validate_project.py` from the project root, using the pinned chess dependency. The validator preserves editorial statuses; future chapter coverage must be extended, not assumed.

## Visual and editorial inspection

All twelve SVG study diagrams were rasterized with CairoSVG 2.9.1 into a temporary review sheet and visually inspected: piece placement, White-at-bottom orientation and coordinate labels were legible and consistent with the intended examples. This is a study-diagram check, not a final print or EPUB layout inspection. A failed preliminary ImageMagick/Playwright rendering attempt was superseded by the successful CairoSVG rasterization; it is not claimed as evidence.

Author self-review checked the rules narrative, early notation introduction, relationship between examples and objectives, explanatory answers, terminal-state distinctions, and qualifications on historical/engine claims. No independent reviewer was used. No learner trial or measured training effect is claimed.

## Limits and gate decisions

Gate A is satisfied for the architecture. Gates B/D have author-reviewed draft evidence. Gate C's registered rule-based machine checks pass, with independent chess review still pending. Gate E retains archival revision and publication-rights follow-ups. Gates F/G are not reached. Chapter status remains DRAFT_COMPLETE.

No engine or tablebase was invoked. Immediate legal/terminal claims are established by rules and legal-reply enumeration. No nonterminal advantage, optimal move, tablebase distance, or theoretical draw is inferred. Constructed FEN validity does not prove arbitrary retrograde reachability. Full-game annotation, archival-original score acquisition, source rights/artwork review and publication formatting remain open as described in `editorial/OPEN_ISSUES.md`.


---

## Chapter evidence ledger

Run 001 · 10 November 2026

| Claim group | Narrative location / registered items | Evidence and method | Status / limits |
|---|---|---|---|
| Board and initial arrangement | §§1.2–1.3; POS-0001 | SRC-0001 Art. 2; reconstructed standard board | Rules checked; coordinates fixed from White's side. |
| Movement and king safety | §§1.4–1.6; POS-0003, POS-0012; EXAMPLE-0001–0004 | SRC-0001 Arts. 3.1–3.10; SAN parsing and legal-move enumeration | Positive lines legal; sideways pinned-rook proposal and failed check response rejected. |
| Twenty legal first moves | §1.3; CHECK-0001 | Manual enumeration plus python-chess legal count | Exact for standard initial position only. |
| Castling | §1.7; POS-0004/0005; CHECK-0004 | SRC-0001 Art. 3.8.2; actual opening replay and stipulated constructed rights | Legal example accepted; transit-attack example rejected. No strategic superiority claim. |
| En passant | §1.7; POS-0006/0007; EXAMPLE-0006/0012 | SRC-0001 Art. 3.7.3.1–2 and king-safety rule; move replay and negative UCI test | Legal capture accepted; rook-exposure capture rejected; declined opportunity expires. |
| Promotion outcomes | §1.7; POS-0008; EXAMPLE-0007/0008 | SRC-0001 Art. 3.7.3.3–5; exhaustive legal replies after each promotion | Queen promotion stalemates; rook promotion leaves legal play. No forced-win or optimal-distance claim. |
| Mate and stalemate | §§1.6/1.8; POS-0009/0010; EXAMPLE-0009 | SRC-0001 Arts. 5.1.1 and 5.2.1; all legal replies enumerated | Terminal claims checked. Constructed teaching line is not attributed to historical players. |
| Other draw mechanisms and resignation | §1.8 | SRC-0001 Arts. 5.1.2, 5.2.2–3, 6.9, 9.2–9.6 | Rules paraphrase checked; complete claim procedures deferred to CH-10-06. |
| SAN/FEN/PGN | §1.9; all data files | SRC-0002 §§8.2.3/16.1; parser and traditional en passant-target export | Technical conventions checked; archival revision date remains unresolved. |
| GAME-0001 metadata | §1.10; games_index.csv | SRC-0003 official reports plus SRC-0004 contemporary score | Players, event context, date, round, color and result corroborated; no archive-original scoresheet obtained. |
| GAME-0001 complete score | master_games.pgn, 32 plies | SRC-0004 displayed mainline transcribed, then parsed and replayed | Complete legal transcription. Official linked replay unavailable; retained as a source limitation. |
| Historical opening fragment | EXAMPLE-0011; POS-0011 | First 12 plies match full registered score; original annotations | Fragment annotated; full-game serious annotation is unfinished. |
| Thought routine and exercise rubric | §1.12; solution diagnostic | Authorial pedagogical interpretation | No measured rating, effectiveness or psychometric claim. |
| Constructed FEN reachability | POS-0003/0005/0007/0008/0009/0010/0012 | python-chess structural validity and move semantics | Not exhaustive retrograde proof. No historical provenance asserted. |

The machine check file records individual outcomes. This evidence ledger interprets what those outcomes support. No engine or tablebase run occurred. A successful legal check does not independently establish historical authenticity, instructional quality, or final publication readiness.

# THE ENCYCLOPEDIA OF CHESS STRATEGY

## Ten-Book Instructional Core · Chess Codex Volume IV

*Original authored teaching material — not an engine-verified solution to the entire 10,000-exercise historical atlas.*

## A practical method for positional decisions

A serious strategy book must teach a player to compare viable plans, identify the opponent's resistance, and calculate the transformations that follow. A pawn-structure label is the beginning of that process, never its conclusion. The chapters below therefore ask for a positional diagnosis, an irreversible-decision map, two candidate plans, and a counterplan. Historical moves are identified as historical, not as uniquely correct. Neither an attractive diagram nor a static geometric witness is a certificate of advantage.

When working from a chess diagram, first identify immediate checks, captures, hanging pieces and pawn breaks that can change the position by force. Then determine which pawn pushes and exchanges are irreversible, who profits from the resulting files and squares, and which player can improve the worst-placed piece. Finally compare the two strongest practical choices with a reply the opponent could genuinely make. If you cannot articulate the opponent's improvement plan, you have not yet produced a complete strategic explanation.

The attached real-game demonstrations are **questions for independent analysis**. The source move is supplied as provenance, not endorsed as best. The illustrative original corpus is dominated by 2013 internet play, so these examples are not assumed to represent grandmaster model games. Expert-annotated games and engine-verified main lines must replace weak examples before a publication-ready critical edition can be asserted.

---

# BOOK 01 — ISOLATED PAWNS AND THE LOGIC OF BLOCKADE

## The strategic problem

An isolated pawn is not an assessment; it is a change in the distribution of responsibility. With no friendly pawn on either adjacent file, its long-term protection must ultimately come from pieces, king activity, or the tactical threat of its advance. The important question is never merely whether a pawn is isolated. It is whether the side with the pawn can convert the temporary freedom of its pieces into something lasting before the opponent coordinates a blockade and exchanges the active pieces.

The standard isolated queen's pawn is a powerful teaching pattern precisely because the pawn can be both strong and weak at the same time. A pawn on d4 may give White open c- and e-files, a route to e5, diagonals for the bishops, and a central break with d4–d5. Against it, Black may seek a durable knight on d5, trade attacking pieces, challenge White's initiative, and reach an endgame in which the pawn is a fixed target. Thus the static property of the pawn and the dynamic property of the position point in opposite directions. An answer that calls the pawn a weakness without evaluating the pieces is unfinished.

Not every isolated pawn is a queen's pawn. A flank pawn can be isolated in a nearly symmetrical endgame without producing the familiar open-file initiative. A backward pawn can be more difficult to advance than an isolated pawn. Two adjacent isolated pawns on the same wing may be vulnerable in different ways. A serious analyst must first classify the position, not apply a slogan about the IQP automatically.

When the isolated pawn belongs to the player to move, test the freeing advance before considering passive protection. What happens after the advance and each natural capture? Can the opponent occupy the square immediately in front of the pawn with an unchallenged minor piece? Is a rook defending the pawn from behind, and what duty does that impose on the rook? Does exchanging queens favor the blockade or allow an active king? If the opponent holds the isolated pawn, reverse the tests: does a blockade cost so much piece activity that it is strategically self-defeating? Can the pawn be attacked twice, and can the blockader be removed?

A model answer should identify the isolated pawn, its blockade square, the pawn's potential freeing break, an active-piece resource, and the opponent's simplest restriction plan. It must separately calculate immediate tactics. A pawn may be isolated yet tactically untouchable, and the answer should say so when supported rather than reciting a generic principle.

## The test of a good decision

Write two rival plans from the same diagram: preserve the isolated pawn for piece activity, and transform the structure through its advance. State which exchanges change the evaluation of these plans. On defense, designate the likely blockading square and explain how the blockader could be exchanged. Never label the pawn objectively weak merely because it is isolated.

## Three sourced training positions

These are *original study prompts*, not solutions. Each position was extracted from a documented Lichess game and must be analyzed for competing plans; the played move is given only so the original game can be located.

### Study 01.01 — ST-e2619b92628c0e316b5c

- **FEN:** `3r2k1/1pq2pp1/p1p1p1bp/2Pr4/3P4/P1P2QP1/5PBP/2R2RK1 b - - 0 24`

![Source-verified strategy diagram 01](diagrams/01.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1889 / 1874.
- **Historic continuation:** R5d7 (`d5d7`). This is not claimed to be best.
- **Source:** https://lichess.org/72e75xpt

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **e5** | e5 Qg4 R5d7 Rfd1 exd4 cxd4 Qa5 | +0.88 | 16 |
| 2 | **Qa5** | Qa5 Qe2 R5d7 Qb2 e5 Bh3 Re7 | +0.24 | 16 |
| 3 | **R5d7** | R5d7 Rfe1 | +0.02 | 16 |

**Recorded game move:** R5d7 (d5d7); separate constrained search: +0.06 at depth 20. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **e5**, with the illustrative opposing answer **Qg4**. The isolated pawn is a target only if a unit can reach it. Compare the computer's first choice with the blockade square before claiming that the isolated pawn deserves immediate attention.

**Checkable change after that first move:** Central opposing-pawn contacts: none → d4–e5; e5–d4. Pawn-free files: open files none → none.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


### Study 01.02 — ST-2d833a0868a67dbfa6ba

- **FEN:** `r1r5/2kn1Q2/2b1p1Np/p3P3/2pP4/P1R5/1q3PPP/1BR3K1 b - - 0 30`

![Source-verified strategy diagram 02](diagrams/02.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1863 / 2150.
- **Historic continuation:** Rf8 (`c8f8`). This is not claimed to be best.
- **Source:** https://lichess.org/fky0495o

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **Bd5** | Bd5 Qe7 Rab8 h4 Kb7 Qxd7+ Rc7 | -4.37 | 17 |
| 2 | **Rf8** | Rf8 Nxf8 Rxf8 Qxf8 Nxf8 Rxc4 Kd7 | -4.59 | 17 |
| 3 | **Kb7** | Kb7 Qxe6 Nb6 Ne7 Qd2 Nxc6 Rxc6 | -5.36 | 16 |

**Recorded game move:** Rf8 (c8f8); separate constrained search: -5.02 at depth 20. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **Bd5**, with the illustrative opposing answer **Qe7**. The isolated pawn is a target only if a unit can reach it. Compare the computer's first choice with the blockade square before claiming that the isolated pawn deserves immediate attention.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files b → b.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


### Study 01.03 — ST-a8a231e1c99204c9d912

- **FEN:** `1r3r1k/6p1/p1p2q1p/2P2p2/1PQ5/P3P1P1/5P1P/2R3K1 b - - 0 28`

![Source-verified strategy diagram 03](diagrams/03.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1848 / 1896.
- **Historic continuation:** Qb2 (`f6b2`). This is not claimed to be best.
- **Source:** https://lichess.org/i1px4fj0

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **Ra8** | Ra8 Qd4 Qxd4 exd4 Rfd8 Rd1 f4 | +4.90 | 19 |
| 2 | **a5** | a5 bxa5 Qf7 Qa4 Qb3 Qxc6 Qxa3 | +4.75 | 19 |
| 3 | **f4** | f4 exf4 Qb2 Kg2 Rbd8 Rf1 Qd2 | +4.70 | 19 |

**Recorded game move:** Qb2 (f6b2); separate constrained search: +4.71 at depth 20. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **Ra8**, with the illustrative opposing answer **Qd4**. The isolated pawn is a target only if a unit can reach it. Compare the computer's first choice with the blockade square before claiming that the isolated pawn deserves immediate attention.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files d → d.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


## End-of-book diagnostic

A complete response to any one of these positions must contain: (1) exact observable features rather than labels alone; (2) a comparison of two realistic candidate plans; (3) at least one reply or resource for the defender; (4) the irreversible transformation each plan intends; and (5) the tactical condition under which that plan must be abandoned. Unverified move superiority should never be presented as a fact.

---

# BOOK 02 — DOUBLED PAWNS, FILES, AND COMPENSATION

## The strategic problem

Doubled pawns arise when one file contains two or more friendly pawns. This is a countable geometrical fact, but its meaning is conditional. A doubled pair may obstruct a rook and leave a pawn vulnerable to frontal attack. It may also control valuable central squares, open the neighboring file, retain the bishop pair, or make a useful half-open file available. To teach doubled pawns competently one must explain what was exchanged to obtain them and what the resulting position offers each side.

The first distinction is between a static doubled chain and doubled pawns that can be undoubled by a timely capture. The former can create a long-term blockage; the latter may represent a temporary inconvenience. The second is between isolated doubled pawns and doubled pawns protected by an adjacent file. The third is between doubled pawns in an endgame—where a pawn majority may fail to create a passer—and doubled pawns in a middlegame, where the extra open line or central control may matter more.

When a side accepts doubled pawns, locate the file it receives. If c-pawns double on the c-file, what becomes of the b-file and d-file? Is there a bishop whose diagonal has improved? Can an enemy knight use an outpost that was previously denied? Identify the front pawn and rear pawn separately: the front pawn might be fixed, while the rear pawn might supply useful support or be blocked from advancing. A blanket counting scheme obscures these differences.

A serious answer compares plans: trade pieces and attack the rear pawn, or keep pieces and exploit weaknesses in the opposite camp; prepare a pawn break to dissolve the doubled pawns, or fix them so they cannot undouble. The counterplan might be to exchange the front pawn at a favorable moment, or use the newly opened adjacent file. Even if the majority has more pawns, it may be functionally unable to produce an outside passer. The student must demonstrate the mechanism, not infer it from material arithmetic.

The key failure mode is confirmation bias: a student sees doubled pawns, then finds only evidence of weakness. Require an explicit compensation column in the assessment. If no such compensation exists, explain why; if it does, state its price and duration.

## The test of a good decision

Describe the doubled file, adjacent file access, frontal blockades, and whether an exchange can undouble the pawn group. Give a plan for fixing the pair and a counterplan for activating it. Explain which side gains from a transition to a reduced-material ending.

## Three sourced training positions

These are *original study prompts*, not solutions. Each position was extracted from a documented Lichess game and must be analyzed for competing plans; the played move is given only so the original game can be located.

### Study 02.01 — ST-7833b074476d89d16eb7

- **FEN:** `2rq1rk1/p3bp1p/2b1pp2/2P5/1p6/1B2P3/PPQ1NPPP/R4RK1 b - - 0 16`

![Source-verified strategy diagram 04](diagrams/04.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1903 / 1922.
- **Historic continuation:** Kh8 (`g8h8`). This is not claimed to be best.
- **Source:** https://lichess.org/7s0h7k2g

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **f5** | f5 Rfd1 Qa5 Nf4 Be4 Qe2 Qxc5 | +0.16 | 16 |
| 2 | **Ba8** | Ba8 Rad1 Qa5 Nf4 Rxc5 Qe2 Bc6 | +0.03 | 15 |
| 3 | **Bb7** | Bb7 Rad1 Qc7 Nf4 a5 Ba4 Qxc5 | +0.01 | 15 |

**Recorded game move:** Kh8 (g8h8); separate constrained search: -0.43 at depth 18. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **f5**, with the illustrative opposing answer **Rfd1**. A capture or exchange may alter doubled pawns without altering the nominal material count. Ask whether the resulting rook files and piece activity compensate for the pawn defect.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files d → d.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


### Study 02.02 — ST-6f75390f3faf0655e71d

- **FEN:** `3rr1k1/1p3pp1/p6p/2qn4/P2Np3/1QP3PP/3B2PK/4R3 b - - 2 28`

![Source-verified strategy diagram 05](diagrams/05.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1911 / 1883.
- **Historic continuation:** e3 (`e4e3`). This is not claimed to be best.
- **Source:** https://lichess.org/tp27bgm1

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **e3** | e3 Bxe3 Nxe3 Qb2 Nc4 Rxe8+ Rxe8 | +5.75 | 20 |
| 2 | **Qb6** | Qb6 Qc2 Qg6 Bc1 e3 Qb3 Qd3 | +4.83 | 19 |
| 3 | **h5** | h5 Bg5 Rd7 Nf5 Qxc3 Qd1 Qe5 | +4.68 | 19 |

**Recorded game move:** e3 (e4e3); separate constrained search: +5.71 at depth 20. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **e3**, with the illustrative opposing answer **Bxe3**. A capture or exchange may alter doubled pawns without altering the nominal material count. Ask whether the resulting rook files and piece activity compensate for the pawn defect.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files d → d.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


### Study 02.03 — ST-3eb9453a9195720976b9

- **FEN:** `r4rk1/p4ppp/1p2pq2/3n4/3PR3/5P2/PP3P1P/1BRQ2K1 b - - 2 20`

![Source-verified strategy diagram 06](diagrams/06.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1914 / 1857.
- **Historic continuation:** Rfd8 (`f8d8`). This is not claimed to be best.
- **Source:** https://lichess.org/p25l96r0

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **Rac8** | Rac8 Rc2 Rfd8 Kg2 Nf4+ Kh1 Qg5 | +3.15 | 17 |
| 2 | **Rad8** | Rad8 Bc2 Rc8 Ra1 Nf4 Kh1 Qg5 | +3.12 | 17 |
| 3 | **Rfc8** | Rfc8 Rc2 Rd8 Kg2 Nf4+ Kh1 Ng6 | +2.87 | 17 |

**Recorded game move:** Rfd8 (f8d8); separate constrained search: +3.06 at depth 19. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **Rac8**, with the illustrative opposing answer **Rc2**. A capture or exchange may alter doubled pawns without altering the nominal material count. Ask whether the resulting rook files and piece activity compensate for the pawn defect.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files c → c.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


## End-of-book diagnostic

A complete response to any one of these positions must contain: (1) exact observable features rather than labels alone; (2) a comparison of two realistic candidate plans; (3) at least one reply or resource for the defender; (4) the irreversible transformation each plan intends; and (5) the tactical condition under which that plan must be abandoned. Unverified move superiority should never be presented as a fact.

---

# BOOK 03 — PASSED PAWNS AND RESTRAINT

## The strategic problem

The passed pawn changes the opponent's allocation of resources. A pawn with no enemy pawn ahead on its own or adjacent files cannot be stopped by another pawn alone. That does not mean it is unstoppable. It may be blockaded by a knight, attacked from behind by a rook, tied down by the opposing king, or sacrificed tactically for perpetual threats. The correct strategic measure is the cost of restraint: how many pieces and tempos does the opponent have to devote to stopping it?

Passed pawns differ in kind. A protected passed pawn controls key squares and can support an invasion even if it never promotes. Connected passers can overload a single defending piece. An outside passer can pull the defending king far from the other wing. A remote passer may be too slow in a middlegame, while a central passer may gain decisive power if pieces have been exchanged. Rook endgames introduce a different geometry: rook activity and side checks often matter more than the bare fact that the passer exists.

Before pushing, calculate what square the pawn will leave behind and which blockading square it will occupy next. Ask whether it is more valuable as an advanced pawn or as a stable restraint on the enemy. An irreversible push can convert a flexible advantage into a permanent target. Before stopping an enemy passer, search for a counter-passer, counterattack on the base, or rook activity that forces the opponent to spend time defending elsewhere.

The training objective is to distinguish three decisions: when to create the passed pawn, when to advance it, and when to use its threat without advancing. The first may require a pawn majority breakthrough; the second can depend on king position and tactical control; the third is frequently the key to converting an advantage with heavy pieces on the board. An expert answer should include a concrete resistance line, even where a general principle appears obvious.

Avoid presenting tablebase-like certainty where no tablebase probe was made. A passed pawn in a position with eight pieces is a strategic factor, not a certified win. Give students a mechanism of pressure rather than a promise of promotion.

## The test of a good decision

Name the passer, its next useful square, the opponent's most economical blockade, and one possibility for using it as a decoy. Compare advancing immediately with improving the supporting king or pieces. Specify what tactical resource could invalidate the general plan.

## Three sourced training positions

These are *original study prompts*, not solutions. Each position was extracted from a documented Lichess game and must be analyzed for competing plans; the played move is given only so the original game can be located.

### Study 03.01 — ST-750ab943a182dcf645db

- **FEN:** `4r1k1/3n3p/Pp1p2pq/2p5/2Pb4/P2PN3/4Q1PP/1RB3K1 b - - 0 24`

![Source-verified strategy diagram 07](diagrams/07.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1882 / 1982.
- **Historic continuation:** Bxe3+ (`d4e3`). This is not claimed to be best.
- **Source:** https://lichess.org/ptk0ld1t

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **Bxe3+** | Bxe3+ Kh1 Qh5 g4 Qe5 Qf3 Bxc1 | +2.55 | 17 |
| 2 | **Qg5** | Qg5 a7 | +0.06 | 17 |
| 3 | **Nf6** | Nf6 h3 Nh5 Qf3 Rf8 Qd5+ Kh8 | 0.00 | 16 |

**Recorded game move:** Bxe3+ (d4e3); separate constrained search: +2.59 at depth 20. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **Bxe3+**, with the illustrative opposing answer **Kh1**. A passed pawn creates a long-term task for the defender. Determine whether the candidate move advances it, maintains its blockade or uses it to draw defending forces away.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files e, f → e, f.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


### Study 03.02 — ST-680f2a2cd49f083eeb1d

- **FEN:** `1br2rk1/2q2pp1/2p3p1/2n1P3/2Q5/4PN1P/RB2KPP1/7R b - - 1 22`

![Source-verified strategy diagram 08](diagrams/08.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1880 / 1893.
- **Historic continuation:** Ne6 (`c5e6`). This is not claimed to be best.
- **Source:** https://lichess.org/tbzasz2u

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **Ne6** | Ne6 Bc3 | -1.94 | 18 |
| 2 | **Nd7** | Nd7 e6 Nb6 exf7+ Rxf7 Qe6 Qd6 | -2.74 | 17 |
| 3 | **Nb7** | Nb7 Ng5 Rfd8 Rb1 Na5 Qxf7+ Qxf7 | -3.66 | 17 |

**Recorded game move:** Ne6 (c5e6); separate constrained search: -1.89 at depth 19. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **Ne6**, with the illustrative opposing answer **Bc3**. A passed pawn creates a long-term task for the defender. Determine whether the candidate move advances it, maintains its blockade or uses it to draw defending forces away.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files a, b, d → a, b, d.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


### Study 03.03 — ST-3a74dd74cb42398d6286

- **FEN:** `rn2kb1r/pp2p1p1/2p3Rp/8/2BP1B2/7q/PPPQ1P2/2KR4 b kq - 0 16`

![Source-verified strategy diagram 09](diagrams/09.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1879 / 1894.
- **Historic continuation:** Qf5 (`h3f5`). This is not claimed to be best.
- **Source:** https://lichess.org/dnqn1g0m

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **Nd7** | Nd7 Be6 Qh4 d5 cxd5 Bxd5 e5 | -4.34 | 17 |
| 2 | **Qf5** | Qf5 Rdg1 Nd7 Be6 Qb5 Qe3 Nf6 | -4.60 | 17 |
| 3 | **Qh5** | Qh5 Rdg1 Nd7 Be6 Qh4 Qe3 Nf6 | -4.48 | 16 |

**Recorded game move:** Qf5 (h3f5); separate constrained search: -4.54 at depth 20. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **Nd7**, with the illustrative opposing answer **Be6**. A passed pawn creates a long-term task for the defender. Determine whether the candidate move advances it, maintains its blockade or uses it to draw defending forces away.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files none → none.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


## End-of-book diagnostic

A complete response to any one of these positions must contain: (1) exact observable features rather than labels alone; (2) a comparison of two realistic candidate plans; (3) at least one reply or resource for the defender; (4) the irreversible transformation each plan intends; and (5) the tactical condition under which that plan must be abandoned. Unverified move superiority should never be presented as a fact.

---

# BOOK 04 — WING MAJORITIES AND MINORITY PLAY

## The strategic problem

A three-to-two majority on one wing is not automatically a winning asset. It is a collection of potential exchanges, some of which create a passed pawn and some of which leave isolated or weak pawns. A numerical majority becomes a strategic plan only after the player has calculated the sequence of pawn contacts and the timing of the opposing king or pieces. In the middlegame, the threat of advancing a majority may gain space or restrain enemy pieces even when promotion is distant.

The distinction between the majority attack and the minority attack is central. With a majority, the aim may be to generate a passer. With a minority, the aim may be to provoke a structural defect in a larger opposing pawn chain. The classical queenside minority attack against a Carlsbad-type formation illustrates this concept, but only when the relevant pieces, files, and central counterplay are considered. Rushing the minority attack while the opponent can break in the center is not principled play; it is strategic tunnel vision.

A high-quality study should map the exact pawn contact sequence. Label what each recapture changes: an isolated pawn, a backward pawn, an open file, or an outside passer. Then map the defender's resources, including a counter-push in the opposite center, occupation of a key file, or an exchange that reduces attacking pieces. A well-prepared break may still be tactically wrong if it exposes a king or loses a piece.

A wing majority is often most powerful after the center is stabilized, because the defending pieces cannot easily abandon their central posts. In a more open position, central threats may override wing arithmetic. The student should be trained to seek two competing plans and identify which plan imposes the greater immediate burden on the opponent.

The central error is to treat pawn count as causal explanation. The useful question is: which pawn will capture, which pawn will recapture, and which square or file will then be accessible?

## The test of a good decision

Compute the likely order of wing exchanges to create a passer or a weakness. State which central break the opponent should consider before your wing plan succeeds. Distinguish a majority conversion plan from a minority structural attack.

## Three sourced training positions

These are *original study prompts*, not solutions. Each position was extracted from a documented Lichess game and must be analyzed for competing plans; the played move is given only so the original game can be located.

### Study 04.01 — ST-22a81b407305687c1b55

- **FEN:** `2r3k1/pp1rbppp/4pB2/2q5/8/2P3N1/PPQ2PPP/R3R1K1 b - - 0 18`

![Source-verified strategy diagram 10](diagrams/10.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1924 / 1977.
- **Historic continuation:** Bxf6 (`e7f6`). This is not claimed to be best.
- **Source:** https://lichess.org/oy0cvp3x

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **gxf6** | gxf6 Red1 | +0.01 | 18 |
| 2 | **Bxf6** | Bxf6 Ne4 Qa5 Rad1 Rcd8 Nxf6+ gxf6 | +0.02 | 17 |
| 3 | **Bd6** | Bd6 Qa4 Bxg3 hxg3 Rd2 Bd4 Qf5 | -4.75 | 17 |

**Recorded game move:** Bxf6 (e7f6); separate constrained search: 0.00 at depth 20. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **gxf6**, with the illustrative opposing answer **Red1**. Pawn majorities and minority attacks require a future sequence of exchanges. Calculate that sequence and the opponent's central counterbreak rather than relying on a numerical pawn count.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files d → d.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


### Study 04.02 — ST-a0e1523141efe4de4ef0

- **FEN:** `r2q1rk1/2pbb1pp/3p2n1/1pBP4/4R3/1B3N1P/PPQ2PP1/R5K1 b - - 0 18`

![Source-verified strategy diagram 11](diagrams/11.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1905 / 1931.
- **Historic continuation:** Kh8 (`g8h8`). This is not claimed to be best.
- **Source:** https://lichess.org/zaklu5dy

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **Bf5** | Bf5 | +0.58 | 16 |
| 2 | **Rxf3** | Rxf3 gxf3 Bxh3 Be3 Bf6 Qe2 Be5 | +0.48 | 15 |
| 3 | **Bf6** | Bf6 Bd4 Bf5 Rae1 Nh4 Nxh4 Bxh4 | +0.09 | 15 |

**Recorded game move:** Kh8 (g8h8); separate constrained search: -0.45 at depth 18. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **Bf5**, with the illustrative opposing answer **(no reply reported)**. Pawn majorities and minority attacks require a future sequence of exchanges. Calculate that sequence and the opponent's central counterbreak rather than relying on a numerical pawn count.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files e → e.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


### Study 04.03 — ST-2daa0bc43a5cb3755a74

- **FEN:** `6kr/2pq3p/p2b1r2/1p3p2/3N2PR/8/PPP2P1P/2KR4 b - - 0 24`

![Source-verified strategy diagram 12](diagrams/12.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1858 / 1869.
- **Historic continuation:** fxg4 (`f5g4`). This is not claimed to be best.
- **Source:** https://lichess.org/3svjw4dk

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **fxg4** | fxg4 Kb1 Rxf2 Nb3 h5 Nc1 Qe7 | +7.38 | 18 |
| 2 | **Bf4+** | Bf4+ Kb1 fxg4 f3 Kf7 Rxg4 c5 | +7.36 | 18 |
| 3 | **Qg7** | Qg7 Kb1 fxg4 h3 gxh3 Rxh3 h5 | +6.53 | 17 |

**Recorded game move:** fxg4 (f5g4); separate constrained search: +7.72 at depth 18. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **fxg4**, with the illustrative opposing answer **Kb1**. Pawn majorities and minority attacks require a future sequence of exchanges. Calculate that sequence and the opponent's central counterbreak rather than relying on a numerical pawn count.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files d, e → d, e.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


## End-of-book diagnostic

A complete response to any one of these positions must contain: (1) exact observable features rather than labels alone; (2) a comparison of two realistic candidate plans; (3) at least one reply or resource for the defender; (4) the irreversible transformation each plan intends; and (5) the tactical condition under which that plan must be abandoned. Unverified move superiority should never be presented as a fact.

---

# BOOK 05 — OPEN FILES, ENTRY SQUARES, AND ROOK ACTIVITY

## The strategic problem

A rook on an open file may be ideally placed, or it may simply point at a well-defended square with no route into enemy territory. The strategic value of a file lies in the availability and control of entry points, often on the seventh rank or near backward pawns. A semi-open file differs from a fully open file because a pawn on the far side can become a target, a shield, or an obstacle. Rook placement cannot be assessed by file labels alone.

A serious rook-file analysis begins with access: which square can the rook occupy, can it double with the second rook, can it penetrate to a seventh-rank square, and what tactics prevent this? Next come competing tasks. Does the rook belong behind a passed pawn, on an open file, on the king's rank, or laterally attacking a weakness? Improving an open file may be slower than a direct tactical operation elsewhere. Conversely, passively defending a pawn can concede the only active file and condemn a sound position to prolonged defense.

Rook coordination depends on the queen and bishops. If a minor piece guards the entry point, trading that guard can be more important than doubling rooks immediately. If the king is exposed, a rook lift might serve an attacking role that outweighs file occupation. The student should identify not only the rook's destination but the sequence of preparatory exchanges that makes it usable.

When both players contest a file, ask who can recapture advantageously after exchanges on that file and who retains a second open file. The side which eventually owns the file may still lose a pawn during the operation. The purpose of calculation is to compare that tactical price against the resulting positional access. A strategic answer that says “double the rooks” without identifying the entry point is merely a slogan.

A strong lesson ends by demonstrating an often-forgotten counterplan: close the file with a pawn advance, deny the entry square, or create a more urgent threat on the opposite wing.

## The test of a good decision

Specify the entry square and the enemy defender that controls it. Compare doubling rooks with a rook lift or placing the rook behind a passed pawn. Explain what happens if the opponent exchanges the first rook on the contested file.

## Three sourced training positions

These are *original study prompts*, not solutions. Each position was extracted from a documented Lichess game and must be analyzed for competing plans; the played move is given only so the original game can be located.

### Study 05.01 — ST-4d4d09b1f9b631c5454d

- **FEN:** `r4rk1/p1qn1pbp/1pb1pnp1/3p4/2P5/1P2PN2/PBQNBPPP/2RR2K1 b - - 3 14`

![Source-verified strategy diagram 13](diagrams/13.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1892 / 1882.
- **Historic continuation:** Rac8 (`a8c8`). This is not claimed to be best.
- **Source:** https://lichess.org/ksrgb389

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **Bb7** | Bb7 Qb1 Qd6 Qa1 Rfc8 a4 Qf8 | -0.76 | 16 |
| 2 | **Qd8** | Qd8 Ba3 Nc5 cxd5 Bxd5 Bxc5 bxc5 | -0.98 | 16 |
| 3 | **Qb7** | Qb7 Qb1 Rfc8 Nd4 Qb8 Nxc6 Rxc6 | -1.05 | 16 |

**Recorded game move:** Rac8 (a8c8); separate constrained search: -3.42 at depth 21. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **Bb7**, with the illustrative opposing answer **Qb1**. Rook activity must produce an entry point, an attack on a target or a useful restraint. The existence of an open file alone does not make the first rook move obligatory.

**Checkable change after that first move:** Central opposing-pawn contacts: c4–d5; d5–c4 → c4–d5; d5–c4. Pawn-free files: open files none → none.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


### Study 05.02 — ST-772baca0b9dcf4a36d8b

- **FEN:** `r2q1rk1/1p1bbpp1/p1n1p2p/3pP3/3P4/P4N2/1P1BNPPP/2RQ1RK1 b - - 2 14`

![Source-verified strategy diagram 14](diagrams/14.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1921 / 1868.
- **Historic continuation:** Rc8 (`a8c8`). This is not claimed to be best.
- **Source:** https://lichess.org/yy4vk3ya

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **Rc8** | Rc8 Rc3 f6 exf6 Bxf6 Re3 Be7 | -0.13 | 16 |
| 2 | **Na5** | Na5 Rc3 Rc8 Rxc8 Bxc8 Nf4 Bd7 | -0.20 | 16 |
| 3 | **Be8** | Be8 Re1 f5 exf6 Bxf6 Nf4 Nxd4 | -0.20 | 16 |

**Recorded game move:** Rc8 (a8c8); separate constrained search: -0.14 at depth 17. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **Rc8**, with the illustrative opposing answer **Rc3**. Rook activity must produce an entry point, an attack on a target or a useful restraint. The existence of an open file alone does not make the first rook move obligatory.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files c → c.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


### Study 05.03 — ST-c09abec0fd6c439f31ff

- **FEN:** `2kr1bnr/ppp2ppp/2q5/3NP3/2P5/8/PP4PP/R1BQ1RK1 b - - 0 14`

![Source-verified strategy diagram 15](diagrams/15.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1839 / 1865.
- **Historic continuation:** Qxc4 (`c6c4`). This is not claimed to be best.
- **Source:** https://lichess.org/4nlysqds

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **Qxc4** | Qxc4 Ne3 Rxd1 Nxc4 Rxf1+ Kxf1 Ne7 | +2.40 | 17 |
| 2 | **Ne7** | Ne7 Qg4+ Kb8 Qh4 Qe8 Qe4 Ng6 | +0.56 | 17 |
| 3 | **Kb8** | Kb8 Qe2 Ne7 Be3 Nxd5 cxd5 Rxd5 | +0.09 | 17 |

**Recorded game move:** Qxc4 (c6c4); separate constrained search: +2.42 at depth 18. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **Qxc4**, with the illustrative opposing answer **Ne3**. Rook activity must produce an entry point, an attack on a target or a useful restraint. The existence of an open file alone does not make the first rook move obligatory.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files d → d.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


## End-of-book diagnostic

A complete response to any one of these positions must contain: (1) exact observable features rather than labels alone; (2) a comparison of two realistic candidate plans; (3) at least one reply or resource for the defender; (4) the irreversible transformation each plan intends; and (5) the tactical condition under which that plan must be abandoned. Unverified move superiority should never be presented as a fact.

---

# BOOK 06 — KNIGHT OUTPOSTS AND WEAK-SQUARE CONTROL

## The strategic problem

A knight outpost is a square, not a piece. The fact that a knight currently occupies a protected central square does not prove it will remain there or that its influence justifies an opportunity cost elsewhere. A strong outpost is one that the opponent has difficulty contesting by pawns, supports useful threats, and does not trap its own forces behind it. Pawn-secure advanced squares are therefore candidates for strategic occupation, but the full evaluation depends on piece exchanges and nearby pawn breaks.

In evaluating an outpost, distinguish the inability to drive the knight away with an enemy pawn from the ability to exchange it with an enemy piece. The latter is often the most important limitation. A knight on d5 that can be exchanged for a bad bishop may be strong in one position and a poor trade in another. Examine whether the knight's influence targets weak pawns, the king, a fixed file, or a potential breakthrough square; if it has no productive task, an outpost can be decorative.

The structural story can reverse quickly. A pawn advance that weakens a square may also open a bishop diagonal or give a rook activity. An opponent may allow the knight to occupy the square and then undermine its support pawn. Counterplay based on a central break can make the outpost temporary. Consequently the correct decision is often not “play the knight to the outpost” but “preserve the possibility of the outpost while preventing a freeing break.”

In a color-complex strategy, knights and bishops are not interchangeable occupiers. Knights can use holes regardless of square color; bishops influence a long diagonal and may become blocked by pawns. An instructive answer explains why this particular unit belongs on this particular square and why the opponent's best defensive trade might be desirable or undesirable.

The goal for the student is to turn a photograph of a strong-looking piece into a plan with entry routes, threats, trading decisions and resistance.

## The test of a good decision

Locate the outpost and identify its pawn support. Find the most plausible piece exchange that would remove its occupant. Examine which central break could undermine its supporting pawn. Explain what the knight threatens after arrival, not merely where it can stand.

## Three sourced training positions

These are *original study prompts*, not solutions. Each position was extracted from a documented Lichess game and must be analyzed for competing plans; the played move is given only so the original game can be located.

### Study 06.01 — ST-3f0fd03e9fd4392cba2e

- **FEN:** `2r2rk1/pp1bbp1p/3p2p1/2nNpP2/2PpP3/3P2PP/PP2N1B1/R4RK1 b - - 4 18`

![Source-verified strategy diagram 16](diagrams/16.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 2062 / 1975.
- **Historic continuation:** Bg5 (`e7g5`). This is not claimed to be best.
- **Source:** https://lichess.org/kyxs4tty

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **Bd8** | Bd8 Rad1 b5 Nc1 Bc6 h4 bxc4 | +1.65 | 17 |
| 2 | **Bg5** | Bg5 h4 Bd8 Nc1 b5 cxb5 Bxb5 | +1.19 | 17 |
| 3 | **Rfe8** | Rfe8 Nc1 | +1.16 | 17 |

**Recorded game move:** Bg5 (e7g5); separate constrained search: +1.18 at depth 18. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **Bd8**, with the illustrative opposing answer **Rad1**. A strong knight square is useful only if its occupant contributes a concrete function. Examine whether the top candidate prepares the outpost or addresses a more urgent tactical or structural issue.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files none → none.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


### Study 06.02 — ST-1c9c6e40df0441a9463b

- **FEN:** `6k1/1prb2np/p1p1prp1/2RnN3/Pq1PR1P1/1P1Q1N1P/5P2/1B4K1 b - - 5 26`

![Source-verified strategy diagram 17](diagrams/17.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1894 / 1866.
- **Historic continuation:** Ne8 (`g7e8`). This is not claimed to be best.
- **Source:** https://lichess.org/1qrg8b54

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **Ne8** | Ne8 Qd1 Nd6 Nd3 Qa3 Re1 b6 | -1.10 | 16 |
| 2 | **Rf8** | Rf8 Ng5 Bc8 Rc4 Qa3 Re1 Ne8 | -1.17 | 15 |
| 3 | **b6** | b6 Rc1 Ne8 Ng5 Nd6 Ree1 Be8 | -1.28 | 15 |

**Recorded game move:** Ne8 (g7e8); separate constrained search: -1.09 at depth 17. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **Ne8**, with the illustrative opposing answer **Qd1**. A strong knight square is useful only if its occupant contributes a concrete function. Examine whether the top candidate prepares the outpost or addresses a more urgent tactical or structural issue.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files none → none.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


### Study 06.03 — ST-e707e6e829ed7467e50b

- **FEN:** `r3k2r/1bq1bp2/ppnp1npp/2pNp3/2P1P3/3P1NP1/PP1B1PBP/R2QR1K1 b kq - 3 16`

![Source-verified strategy diagram 18](diagrams/18.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1863 / 2061.
- **Historic continuation:** Nxd5 (`f6d5`). This is not claimed to be best.
- **Source:** https://lichess.org/1jdapf7y

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **Qd8** | Qd8 b4 Bc8 Rb1 Kf8 bxc5 bxc5 | -0.86 | 16 |
| 2 | **Nxd5** | Nxd5 exd5 Nd4 Nxd4 cxd4 b4 Kf8 | -1.53 | 15 |
| 3 | **Qb8** | Qb8 Nxb6 Ra7 Bh3 Qd8 Nd5 a5 | -1.71 | 15 |

**Recorded game move:** Nxd5 (f6d5); separate constrained search: -1.63 at depth 19. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **Qd8**, with the illustrative opposing answer **b4**. A strong knight square is useful only if its occupant contributes a concrete function. Examine whether the top candidate prepares the outpost or addresses a more urgent tactical or structural issue.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files none → none.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


## End-of-book diagnostic

A complete response to any one of these positions must contain: (1) exact observable features rather than labels alone; (2) a comparison of two realistic candidate plans; (3) at least one reply or resource for the defender; (4) the irreversible transformation each plan intends; and (5) the tactical condition under which that plan must be abandoned. Unverified move superiority should never be presented as a fact.

---

# BOOK 07 — THE BISHOP PAIR, COLOR COMPLEXES, AND EXCHANGES

## The strategic problem

The bishop pair is a strategic resource whose value is partly potential. Two bishops can exert pressure on both color complexes, and in an open position their long-range coordination may be difficult for a knight and bishop to match. In a locked center with fixed pawn chains, however, a knight may be more useful than a bishop hemmed in behind its own pawns. The correct question is how the structure may change and which exchanges favor the resulting position.

A player with two bishops should identify useful pawn breaks that open diagonals, a king wing that can be pressured from a distance, and squares on which an opposing knight could establish a blockade. The opponent may seek to close the center, exchange one bishop, exploit the knight's compact maneuvering range, or create a protected outpost. A bishop pair without pawn breaks can be an attractive but inert possession.

Do not confuse possessing two bishops with possessing the advantage. Material imbalances often reflect concrete costs: a damaged pawn structure, a development lead, an active knight, or king exposure. The high-quality problem must ask the student to price those costs. Sometimes exchanging one bishop is correct because it wins a pawn, fixes a target, or removes the defender of critical squares. Sometimes retaining both bishops is essential because the opponent has no satisfactory way to meet a long-term opening of the position.

Color-complex weaknesses interact with the bishop pair. An opponent whose remaining bishop controls only light squares may lack adequate defense on dark squares; but this matters only if the attacking side has a way to enter those squares. Trading bishops can amplify or repair this problem. The key is to understand what each exchange leaves behind.

A good strategic solution therefore presents at least two structures: the current one, and a plausible transformed structure after a pawn break or minor-piece trade. Compare the activity of both sides' pieces under each structure. The material label becomes useful only when connected to these trajectories.

## The test of a good decision

Identify the bishop pair and the diagonals each bishop could eventually use. State one pawn break that increases their scope and one defensive plan that reduces it. Evaluate whether exchanging one bishop for a knight would resolve a color-complex weakness or concede long-term pressure.

## Three sourced training positions

These are *original study prompts*, not solutions. Each position was extracted from a documented Lichess game and must be analyzed for competing plans; the played move is given only so the original game can be located.

### Study 07.01 — ST-a0ed1e167df05b14f1ce

- **FEN:** `r3kb1r/pp1q1ppp/4p1b1/3pB3/3P4/8/PPP2PPP/RN1Q1RK1 b kq - 1 12`

![Source-verified strategy diagram 19](diagrams/19.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1926 / 1901.
- **Historic continuation:** Rc8 (`a8c8`). This is not claimed to be best.
- **Source:** https://lichess.org/qqia5qqs

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **f6** | f6 Bf4 Be7 Re1 Kf7 c3 Rhc8 | +0.56 | 15 |
| 2 | **Qa4** | Qa4 Nc3 | +0.48 | 15 |
| 3 | **h5** | h5 Re1 Qa4 Nc3 Qc6 Rc1 f6 | +0.43 | 14 |

**Recorded game move:** Rc8 (a8c8); separate constrained search: +0.36 at depth 20. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **f6**, with the illustrative opposing answer **Bf4**. The bishop pair is potential energy: look for breaks, open diagonals and trades that transform the balance. Ask what the defender obtains if one bishop is exchanged.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files none → none.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


### Study 07.02 — ST-ba9858edf1ae88fa56eb

- **FEN:** `2rq1rk1/2pb2p1/pp1p1b1p/3Ppp2/2P1P3/P1NB4/1P3PPP/2RQ1RK1 b - - 0 18`

![Source-verified strategy diagram 20](diagrams/20.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1973 / 1891.
- **Historic continuation:** f4 (`f5f4`). This is not claimed to be best.
- **Source:** https://lichess.org/9ia4rmxf

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **f4** | f4 Be2 Qe8 b4 Be7 Kh1 g6 | +0.16 | 17 |
| 2 | **Bg5** | Bg5 Ra1 f4 Be2 Ra8 b4 Kh7 | +0.10 | 17 |
| 3 | **g6** | g6 b4 Bg5 Rb1 Be7 Kh1 Qe8 | -0.02 | 16 |

**Recorded game move:** f4 (f5f4); separate constrained search: +0.06 at depth 20. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **f4**, with the illustrative opposing answer **Be2**. The bishop pair is potential energy: look for breaks, open diagonals and trades that transform the balance. Ask what the defender obtains if one bishop is exchanged.

**Checkable change after that first move:** Central opposing-pawn contacts: e4–f5; f5–e4 → none. Pawn-free files: open files none → none.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


### Study 07.03 — ST-3ec0f60e7ab4a8e35f13

- **FEN:** `2r4r/1bq3pp/p1k1p3/1p1nP3/2pPBP1Q/2P5/P6P/R1BR2K1 b - - 0 24`

![Source-verified strategy diagram 21](diagrams/21.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1885 / 1902.
- **Historic continuation:** Kb6 (`c6b6`). This is not claimed to be best.
- **Source:** https://lichess.org/rmip3mqa

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **Kb6** | Kb6 Ba3 Qf7 Bc5+ Kc7 Bd6+ Kb6 | 0.00 | 16 |
| 2 | **Qf7** | Qf7 Ba3 Kb6 Bc5+ Kc7 Bd6+ Kb6 | 0.00 | 16 |
| 3 | **Qd7** | Qd7 Ba3 | -0.21 | 16 |

**Recorded game move:** Kb6 (c6b6); separate constrained search: 0.00 at depth 22. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **Kb6**, with the illustrative opposing answer **Ba3**. The bishop pair is potential energy: look for breaks, open diagonals and trades that transform the balance. Ask what the defender obtains if one bishop is exchanged.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files none → none.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


## End-of-book diagnostic

A complete response to any one of these positions must contain: (1) exact observable features rather than labels alone; (2) a comparison of two realistic candidate plans; (3) at least one reply or resource for the defender; (4) the irreversible transformation each plan intends; and (5) the tactical condition under which that plan must be abandoned. Unverified move superiority should never be presented as a fact.

---

# BOOK 08 — KING SHELTER, ATTACK, AND DEFENSIVE PRIORITIES

## The strategic problem

A sparse pawn shield around a king is a measurable feature, but it is not yet an attack. King safety depends on forcing moves, open lines, the attacking pieces' access routes, and the defender's coordination. A king with missing pawns can be quite safe behind active heavy pieces, while a king behind three intact pawns can be mated by a well-timed sacrifice. Teaching king shelter as a fixed score invites serious misconceptions.

The first step is to locate lines toward the king: which files or diagonals are open, which squares form the entry route, and which defender could be exchanged or deflected? The second is to calculate forcing moves before forming slower plans. Pawn storms near opposite-side castled kings can be sound because pushing a shield pawn may create an attacking lever, but each advance also leaves holes that the opponent can exploit. King safety is necessarily dynamic and reciprocal.

When considering a pawn advance around one's own king, differentiate a prophylactic air square from a weakening move. A move like h3 or ...h6 may stop an enemy piece from invading or may give it a hook. The verdict depends on the location of the bishops, queens, and potential sacrifices. Likewise, a pawn majority on the kingside can be an attacking asset and a source of shelter defects at the same time.

Defensive planning is not merely passive retreat. The defender may choose exchanges of attacking pieces, interference on an open file, a counterattack against the opponent's king, or a timely pawn break that cuts the attacking coordination. A strong instructional answer identifies the defender's **most disruptive** practical resource rather than assuming the attacker has an uninterrupted plan.

The objective of the chapter is to train a complete safety diagnosis: threats now, threats in two moves, which defensive piece is overloaded, which pawn hooks matter, and which opposite-side resource changes the pace of play.

## The test of a good decision

List each concrete attacker with a route to the king and each defender controlling an entry square. Calculate checks and captures before recommending any pawn storm. Give one active defensive resource and explain why simple shelter counting can mislead in this position.

## Three sourced training positions

These are *original study prompts*, not solutions. Each position was extracted from a documented Lichess game and must be analyzed for competing plans; the played move is given only so the original game can be located.

### Study 08.01 — ST-a6278df26b5e1e06080d

- **FEN:** `rn1q1rk1/ppp1bpp1/6p1/3p4/3Pn1P1/1QN1PN1P/PP3P2/R1B2RK1 b - - 3 12`

![Source-verified strategy diagram 22](diagrams/22.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1895 / 1888.
- **Historic continuation:** Nxc3 (`e4c3`). This is not claimed to be best.
- **Source:** https://lichess.org/qqe13eu1

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **Nxc3** | Nxc3 bxc3 | +0.02 | 18 |
| 2 | **c6** | c6 Nxe4 dxe4 Ne5 Nd7 Nxg6 Re8 | -0.56 | 17 |
| 3 | **Nc6** | Nc6 Nxd5 Kh7 Nc3 Nxc3 bxc3 f5 | -1.10 | 17 |

**Recorded game move:** Nxc3 (e4c3); separate constrained search: -0.17 at depth 20. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **Nxc3**, with the illustrative opposing answer **bxc3**. Pawn-shell counting is only an initial warning. Identify forcing moves and defensive counterplay before concluding the king is actually exposed.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files none → none.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


### Study 08.02 — ST-8381f8d7b3756efe53d8

- **FEN:** `r2q1rk1/2p2p2/1n2pbpp/p2p4/3P4/2PQ1N2/PPBNRPPP/R5K1 b - - 1 16`

![Source-verified strategy diagram 23](diagrams/23.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1871 / 2027.
- **Historic continuation:** a4 (`a5a4`). This is not claimed to be best.
- **Source:** https://lichess.org/7qbic11d

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **a4** | a4 h4 c5 dxc5 Nd7 c6 Nc5 | -4.87 | 20 |
| 2 | **Nd7** | Nd7 Ne5 Bxe5 dxe5 Rb8 Rb1 a4 | -4.99 | 20 |
| 3 | **Rb8** | Rb8 Rb1 Nd7 b4 axb4 cxb4 Bg7 | -5.04 | 20 |

**Recorded game move:** a4 (a5a4); separate constrained search: -5.51 at depth 22. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **a4**, with the illustrative opposing answer **h4**. Pawn-shell counting is only an initial warning. Identify forcing moves and defensive counterplay before concluding the king is actually exposed.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files none → none.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


### Study 08.03 — ST-a30439fe9c371da43c5a

- **FEN:** `rn1q3r/pp3kp1/2pbpnp1/7p/3P3P/2PB2N1/PPQ2PP1/R1B1K2R b KQ - 2 12`

![Source-verified strategy diagram 24](diagrams/24.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1851 / 1916.
- **Historic continuation:** Qc7 (`d8c7`). This is not claimed to be best.
- **Source:** https://lichess.org/usmba0yq

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **Kg8** | Kg8 Bxg6 Nbd7 Qe2 Nf8 Bc2 Qc7 | -3.92 | 18 |
| 2 | **Qc7** | Qc7 Bxg6+ Ke7 Ne4 Nxe4 Qxe4 Nd7 | -4.04 | 18 |
| 3 | **Nbd7** | Nbd7 Bxg6+ Kg8 Qe2 Nf8 Bc2 Qc7 | -4.04 | 17 |

**Recorded game move:** Qc7 (d8c7); separate constrained search: -4.25 at depth 19. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **Kg8**, with the illustrative opposing answer **Bxg6**. Pawn-shell counting is only an initial warning. Identify forcing moves and defensive counterplay before concluding the king is actually exposed.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files none → none.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


## End-of-book diagnostic

A complete response to any one of these positions must contain: (1) exact observable features rather than labels alone; (2) a comparison of two realistic candidate plans; (3) at least one reply or resource for the defender; (4) the irreversible transformation each plan intends; and (5) the tactical condition under which that plan must be abandoned. Unverified move superiority should never be presented as a fact.

---

# BOOK 09 — CENTRAL PAWN TENSION, BREAKS, AND THE TIMING OF EXCHANGES

## The strategic problem

Central pawn tension exists when opposing pawns have a real capturing relation that may transform the center. The essential feature is **mutual structural choice**, not merely the presence of a legal capture by a central pawn. Capturing a knight with a pawn may be a useful tactical transformation, but that alone does not teach how to maintain or resolve tension between opposing pawn chains. The previous exercise selection was too broad here, and this chapter uses the strict pawn-against-pawn definition.

Three choices recur in positions with genuine tension: capture, advance, or maintain. Capturing resolves contact but opens files and squares. Advancing may gain space and close lines but can create a fixed pawn chain. Maintaining the contact preserves options and can force the opponent to commit first. None is a universal strategic rule: the right decision often depends on which side benefits from opening a specific file, which bishop becomes strong, where each knight can settle, and which king can tolerate the change.

The causal sequence matters. First determine the pawns that can capture one another and identify all sensible recaptures. Next consider whether a piece can occupy the vacated square with tempo or whether a rook gains an open file. Finally inspect the new weak squares and the opponent's freeing break. A center may be closed on one file but opening on another. The value of a pawn break can depend entirely on one defender's placement or an intermediate check.

A high-level answer should not just say “Black can play ...cxd4.” It should explain whether ...cxd4 improves the black bishop, yields an isolated pawn, changes the c-file, or gives White a knight outpost. If the original player chose some other move, that historical choice is evidence of one player's decision—not proof that preserving tension was best. Compare two coherent candidate plans and the opponent's best practical objection to each.

The chapter's central lesson is that tension has value as an option. To exchange too early can surrender that option; to maintain tension without purpose can let the opponent choose a favorable time. Strong strategy is the art of understanding **which player benefits from choosing when the structure changes**.

## The test of a good decision

Identify the opposing central pawns actually in contact. Calculate capture and recapture branches, then compare the open files, weak squares and piece diagonals that result. Give a credible plan for maintaining tension and a credible counterplan. Do not use a pawn capture of a piece as proof of pawn-to-pawn tension.

## Three sourced training positions

These are *original study prompts*, not solutions. Each position was extracted from a documented Lichess game and must be analyzed for competing plans; the played move is given only so the original game can be located.

### Study 09.01 — ST-254182d09f245f091cbd

- **FEN:** `r1b4r/1p2kpp1/p1np1n1p/4p3/4PP2/2NB4/PPP3PP/R1B1K2R b KQ - 0 12`

![Source-verified strategy diagram 25](diagrams/25.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1881 / 1899.
- **Historic continuation:** b5 (`b7b5`). This is not claimed to be best.
- **Source:** https://lichess.org/8k91yuc6

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **Be6** | Be6 a3 | -0.12 | 16 |
| 2 | **Nb4** | Nb4 b3 Bd7 Ba3 Nxd3+ cxd3 Ke6 | -0.16 | 15 |
| 3 | **b5** | b5 a4 Be6 axb5 axb5 Rxa8 Rxa8 | -0.25 | 15 |

**Recorded game move:** b5 (b7b5); separate constrained search: -0.27 at depth 20. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **Be6**, with the illustrative opposing answer **a3**. The central tension concerns pawn-against-pawn contact; it cannot be diagnosed solely from a pawn capture of a piece. Ask which recapture changes the files, color complexes and occupation squares.

**Checkable change after that first move:** Central opposing-pawn contacts: e5–f4; f4–e5 → e5–f4; f4–e5. Pawn-free files: open files none → none.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


### Study 09.02 — ST-fa118cbcb98b331524f2

- **FEN:** `r2qk2r/pp2bppp/4pn2/3pN3/2P5/1P1bP2P/PB1N1PP1/2RQK2R b Kkq - 1 12`

![Source-verified strategy diagram 26](diagrams/26.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1880 / 1893.
- **Historic continuation:** dxc4 (`d5c4`). This is not claimed to be best.
- **Source:** https://lichess.org/fbsa0nne

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **dxc4** | dxc4 Ndxc4 Bb4+ Bc3 Bxc3+ Rxc3 Bxc4 | -0.17 | 17 |
| 2 | **Bg6** | Bg6 h4 Bb4 a3 Bxd2+ Qxd2 O-O | -0.50 | 17 |
| 3 | **Be4** | Be4 O-O | -0.58 | 17 |

**Recorded game move:** dxc4 (d5c4); separate constrained search: -0.08 at depth 22. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **dxc4**, with the illustrative opposing answer **Ndxc4**. The central tension concerns pawn-against-pawn contact; it cannot be diagnosed solely from a pawn capture of a piece. Ask which recapture changes the files, color complexes and occupation squares.

**Checkable change after that first move:** Central opposing-pawn contacts: c4–d5; d5–c4 → none. Pawn-free files: open files none → d.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


### Study 09.03 — ST-56686e320856b091529a

- **FEN:** `rnbq2k1/pp2b1pp/2pp1r2/4p2P/3P4/2PBP3/PP3PQ1/RN2K1NR b KQ - 1 12`

![Source-verified strategy diagram 27](diagrams/27.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1897 / 1873.
- **Historic continuation:** exd4 (`e5d4`). This is not claimed to be best.
- **Source:** https://lichess.org/1g7peplq

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **Bf5** | Bf5 Bxf5 Rxf5 Nd2 exd4 cxd4 Qa5 | +0.08 | 16 |
| 2 | **exd4** | exd4 cxd4 Qa5+ Nc3 Na6 O-O-O Bf5 | -0.28 | 16 |
| 3 | **Qb6** | Qb6 dxe5 | -0.13 | 15 |

**Recorded game move:** exd4 (e5d4); separate constrained search: -0.26 at depth 18. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **Bf5**, with the illustrative opposing answer **Bxf5**. The central tension concerns pawn-against-pawn contact; it cannot be diagnosed solely from a pawn capture of a piece. Ask which recapture changes the files, color complexes and occupation squares.

**Checkable change after that first move:** Central opposing-pawn contacts: d4–e5; e5–d4 → d4–e5; e5–d4. Pawn-free files: open files none → none.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


## End-of-book diagnostic

A complete response to any one of these positions must contain: (1) exact observable features rather than labels alone; (2) a comparison of two realistic candidate plans; (3) at least one reply or resource for the defender; (4) the irreversible transformation each plan intends; and (5) the tactical condition under which that plan must be abandoned. Unverified move superiority should never be presented as a fact.

---

# BOOK 10 — PAWN ISLANDS, FIXED WEAKNESSES, AND ENDGAME TRANSITIONS

## The strategic problem

A pawn island is a contiguous group of friendly pawn files separated from other friendly pawn files by at least one empty file. This structural statistic can be useful in endgames because separated groups may require different defenders. Yet the raw number of islands does not tell us whether the king can reach the weak pawn, whether a rook is active, whether one island contains a dangerous passer, or which side can trade to a favorable structure.

The key pedagogical distinction is between fragmenting the pawns and fixing them. A side with three islands may enjoy a dynamic middlegame if open files provide active pieces. A side with two islands may have a backward pawn that cannot be defended adequately after queen exchanges. The position must be assessed by the mobility, targets, and defensive resources of actual pawns, not an aesthetic preference for compactness.

Endgame transitions reveal how structure influences planning. When many pieces remain, a weak pawn may be impossible to approach. After one exchange, the same pawn may become an accessible target. Conversely, a nominally weak island can be saved when an active rook ties down the attacking king. For this reason the student must predict the structure after trades, including whether a pawn majority can produce a passer and whether the kings' paths are available.

The best analysis identifies targets with specific move-order requirements. Is it necessary to fix a pawn on a dark square before attacking it with a bishop? Must a rook penetrate the seventh rank first? Does an exchange of minor pieces improve or worsen the defender's holding chances? The answer must connect structural facts to a sequence of actual strategic operations.

A mature approach to pawn islands also studies counterplay. The defender can sometimes sacrifice a weak pawn to activate the king, create an outside passer, or seize a file. The failure mode is to assume that the player with fewer pawn islands has a universal endgame advantage. The student must state which mechanism would realize the supposed advantage and when it can be prevented.

## The test of a good decision

Count each side's pawn islands, but then name the most accessible target and the active piece which could attack it. Compare the position before and after an exchange of queens or rooks. Describe one defensive counterplay resource, including a possible pawn sacrifice that changes the king race.

## Three sourced training positions

These are *original study prompts*, not solutions. Each position was extracted from a documented Lichess game and must be analyzed for competing plans; the played move is given only so the original game can be located.

### Study 10.01 — ST-bc5450ecd9bf8a1f2cf0

- **FEN:** `r1b2rk1/ppp1nppp/2np2q1/8/2B1P3/1QB3N1/PP3PPP/3R1RK1 b - - 1 12`

![Source-verified strategy diagram 28](diagrams/28.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1942 / 1882.
- **Historic continuation:** Be6 (`c8e6`). This is not claimed to be best.
- **Source:** https://lichess.org/dmhrtiol

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **Qg5** | Qg5 f4 | -0.92 | 16 |
| 2 | **Kh8** | Kh8 f4 f6 Rde1 Qe8 h3 Rb8 | -0.99 | 15 |
| 3 | **Rb8** | Rb8 f4 b5 Bd5 Nxd5 f5 Qg5 | -1.09 | 15 |

**Recorded game move:** Be6 (c8e6); separate constrained search: -1.21 at depth 20. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **Qg5**, with the illustrative opposing answer **f4**. Pawn islands affect long-term targets but are secondary to active pieces. Test whether the first move creates or removes a fixed pawn weakness and how the ending would change.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files none → none.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


### Study 10.02 — ST-dfb8c1a47558b0eca7aa

- **FEN:** `r2qk2r/ppp1bppp/1nn1p3/4Pb2/2PP4/P1N1BN2/1P2B1PP/2RQK2R b Kkq - 2 12`

![Source-verified strategy diagram 29](diagrams/29.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1887 / 1861.
- **Historic continuation:** Bh4+ (`e7h4`). This is not claimed to be best.
- **Source:** https://lichess.org/khgzwjub

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **f6** | f6 O-O fxe5 d5 Nd4 Nxd4 exd4 | -0.94 | 17 |
| 2 | **O-O** | O-O d5 Na5 Bxb6 axb6 b4 Nc6 | -1.51 | 17 |
| 3 | **Na5** | Na5 d5 O-O Bxb6 axb6 b4 Nc6 | -1.64 | 17 |

**Recorded game move:** Bh4+ (e7h4); separate constrained search: -2.09 at depth 17. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **f6**, with the illustrative opposing answer **O-O**. Pawn islands affect long-term targets but are secondary to active pieces. Test whether the first move creates or removes a fixed pawn weakness and how the ending would change.

**Checkable change after that first move:** Central opposing-pawn contacts: none → e5–f6; f6–e5. Pawn-free files: open files none → none.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


### Study 10.03 — ST-6b20e7029fd265d78d9c

- **FEN:** `r1bq3r/ppp2kpp/3bpn2/3n2B1/2BP4/8/PPP1QPPP/RN3RK1 b - - 3 12`

![Source-verified strategy diagram 30](diagrams/30.svg){.chess-diagram}

- **Player to move:** Black; **source event:** Rated Classical game; **players' ratings:** 1825 / 1936.
- **Historic continuation:** h6 (`h7h6`). This is not claimed to be best.
- **Source:** https://lichess.org/cpcxdkpt

**Before looking at the historical game:** identify the actual structural witness; calculate immediate tactical resources; propose one plan and a distinct alternative; give the opponent a concrete plan of resistance. Reject any option that fails tactically even if it appears strategically attractive.

**Independent computational note — candidate plans, not a proven strategic verdict.**

Stockfish 16; three bounded-search candidates (~0.65 s analysis per position; root search depth recorded below). Evaluation is in pawns, **from the perspective of the side to move**. Different candidate lines can share tactical transpositions; search depths are not equal to absolute certainty.

| Search | First move | Sample continuation (SAN) | Engine score | Depth |
|---|---|---|---:|---:|
| 1 | **h6** | h6 Bxf6 Qxf6 Nd2 Qxd4 Rae1 Rf8 | +3.13 | 17 |
| 2 | **Rf8** | Rf8 Nd2 Kg8 Rae1 h6 Bh4 b5 | +3.00 | 17 |
| 3 | **Bf4** | Bf4 Bxf6 Qxf6 g3 Bh6 Qh5+ Ke7 | +2.56 | 17 |

**Recorded game move:** h6 (h7h6); separate constrained search: +3.07 at depth 19. **Do not directly subtract scores from separate time/depth budgets as a proven move loss.**

**Positional reading:** The engine's first sampled candidate is **h6**, with the illustrative opposing answer **Bxf6**. Pawn islands affect long-term targets but are secondary to active pieces. Test whether the first move creates or removes a fixed pawn weakness and how the ending would change.

**Checkable change after that first move:** Central opposing-pawn contacts: none → none. Pawn-free files: open files none → none.

**What this example can establish:** legal candidate moves, bounded analytical alternatives, and precisely reconstructed pawn geometry. **What it cannot establish:** that the first candidate is an optimal strategic plan, that the historical game move was wrong, or that all required defensive variations have been exhausted.


## End-of-book diagnostic

A complete response to any one of these positions must contain: (1) exact observable features rather than labels alone; (2) a comparison of two realistic candidate plans; (3) at least one reply or resource for the defender; (4) the irreversible transformation each plan intends; and (5) the tactical condition under which that plan must be abandoned. Unverified move superiority should never be presented as a fact.

---

# Final synthesis — the plan is not the position

The ten themes are tools of observation rather than ten independent laws. Strong chess decisions often arise where two themes conflict: advancing a passed pawn exposes the king; trading a knight gives up an outpost but repairs a pawn chain; an exchange on an open file replaces dynamic rook activity with a weak endgame pawn. A player's task is to evaluate the entire change, including what the opponent can do with the newly freed resources. This manuscript is a serious authorial foundation, **not a claim that the full 10,000-exercise computational atlas has been rewritten to this standard.**

## Bibliographic orientation and evidence

The conceptual teaching goals have been compared with the broad instructional scope of Jacob Aagaard's *Grandmaster Preparation: Positional Play* and *Strategic Play*, alongside the Chess Codex's existing historical study bibliography. No copyrighted annotations are reproduced. Official chess laws are available from FIDE's 2023 Laws of Chess. Chess-engine lines and specialist review of the examples remain separate requirements.
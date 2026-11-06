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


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


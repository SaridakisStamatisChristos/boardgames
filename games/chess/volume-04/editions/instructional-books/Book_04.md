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


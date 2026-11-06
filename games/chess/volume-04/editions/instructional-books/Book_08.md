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


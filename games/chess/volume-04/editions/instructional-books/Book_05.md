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


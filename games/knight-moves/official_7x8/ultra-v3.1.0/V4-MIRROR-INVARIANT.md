# Structural opening theorem: rank-reflection defence (straight geometry)

## Scope and result

This is a horizon-free strategy proof for the implemented 7x8 **straight**
passing geometry, for either identity of the first mover. It is not a
claim about queen geometry. It does not depend on the 19-ply compact
certificate experiment or any finite search cutoff.

Let r,c denote zero-based row and column. Define R(r,c)=(7-r,c).
Call the first player F, the second S. F's home half is its four rows
nearest its initial goal-opposite rank; S's is the opposite half.
At the start of every F turn maintain:

1. S's block set is R(F's block set), with no overlap.
2. S's carrier is R(F's carrier).
3. F's carrier is in F's home half and S's carrier is in S's home half.

The official initial position satisfies all three. Whenever F plays a
legal move and the live game has not ended, S replies with the reflected
move (including a reflected pass path, if needed).

**Theorem.** Under straight passes and the implemented threefold draw
adjudication, this strategy guarantees a draw to S against every F
strategy. In particular F has no forced win. The first-player optimal
outcome interval changes from [-1,+1] to [-1,0] in straight geometry,
using -1=loss, 0=draw, +1=win. The alternative that S has a different
winning strategy remains open. Queen geometry remains [-1,+1].
The theorem also implies nonloss in the board-only model in which
infinite play is a draw. It does not assert that F can force a draw.

## Proof

R is an involutive, fixed-point-free board automorphism preserving
orthogonal and knight geometry. For a legal F knight move a -> b,
R(a) is an S noncarrier and R(b) is empty before the move. The four
squares a,b,R(a),R(b) are distinct: a and R(a) differ, b and R(b)
differ, a differs from b, and b=R(a) or a=R(b) contradicts b being
empty. After F moves, R(a) and R(b) are unchanged; therefore S's
reflected knight move is legal, and both block sets are again paired.
Neither carrier moves and the two half conditions remain true.

Consider any F straight pass segment from a to b on a paired board.
Horizontal segments cannot cross the centreline. For a vertical
crossing, write the lower and upper row indices as u<=3 and v>=4;
the column is shared. If u+v=7, the endpoints are reflected images,
which would require F and S blocks on the same square, impossible.
If u+v<7, row 7-v is strictly between u and v; S's block at R(b)
(where b denotes the upper endpoint) obstructs the segment.
If u+v>7, row 7-u is strictly between u and v; S's block at R(a)
(where a denotes the lower endpoint) obstructs the segment.
The argument is independent of pass direction or first identity.
Thus no legal orthogonal segment between F's blocks crosses the
centreline. A chain of segments cannot cross it either. F's carrier
remains in its home half, so F does not score. Passing changes no
block occupancy. Reflection of every legal segment has the same
geometry and reflected opposing occupancy, so the entire reflected
path is legal for S, beginning at its unchanged reflected carrier.
Its endpoint is in S's home half and cannot score. The carrier
pairing is restored after the reply.

By induction the invariant is restored after every completed pair;
neither side ever scores at either half of a pair. Mobility is
guaranteed by the existing independent 367290-placement theorem,
so no no-move terminal is possible. If a third occurrence happens
mid-pair or at its end, live adjudication stops immediately in a
draw. Otherwise play continues. The exact board-and-turn state
space is finite, so an infinite continuation without a third
occurrence is impossible. This proves the claimed draw guarantee.

The invariant covers C(28,5)*5*2^4 = 7,862,400 valid paired
board-and-carrier configurations per first identity (not a claim
all are reachable). This is a symbolic count, not enumerated game
states. The raw fixed-geometry board/carrier/turn combinatorial
count before legality filters is C(56,5)*C(51,5)*50 =
448,648,848,648,000, not a practical search target.

## Independent falsification and boundaries

The Python audit exhausts all ordered local orthogonal segments,
centreline crossing cases, knight pairs and relevant reflected
occupancy configurations. It also reproduces the global mobility
census, checks 1024 generated valid paired full boards with every
legal first move, and replays both first identities' repetition
draw examples. These regression samples do not substitute for the
inductive proof. The independent JS implementation provides a
proposed mirror round, never bypasses live repetition adjudication,
and rejects off-invariant and queen inputs.

Queen geometry has a concrete **11-ply** legal first-player win
against pure rank mirroring, with no preceding threefold draw:
```
F block 1->16   S block 50->37
F block 16->31  S block 37->24
F block 31->46  S block 24->11
F block 46->55  S block 11->6
F block 2->15   S block 51->36
F pass 3->15->55 (goal)
```
This refutes extrapolation of the mirror theorem to queen passes,
not the possibility of some other defensive strategy. Diagonal
segments can cross the centreline without an opposing reflected
endpoint on their interior. The counterexample is against one
fixed policy, not a forced opening win.

A stronger restricted-policy counterexample allows S, after each F
move, to choose **any** legal reply restoring rank reflection or
180-degree rotational pairing, or an immediate S goal. The audit
regenerates all such replies independently at every S node and
checks the entire two-leaf strategy tree with exact threefold
history. Both branches end in F goals at ply 11. The JS diagnostic found the tree in 340 visits at horizon 11 after
an inconclusive 100000-visit attempt at horizon 9; minimality
is not claimed. This rules out even adaptive switching between
these two global pairing symmetries as a sufficient queen
defence, but not a general queen nonloss strategy.

No live solver, UI, previous proof schema, finite proof result, or
verification cap is modified. The 19-ply shared certificate
producer and verifier remain archived in merged PR #32 comments
7245178715 and 7245184593; production integration is deferred to
focus on structural opening results. No automated outcome claim
is injected into the live-game solver by this PR.

## Reproduction

```sh
node --test test_mirror_strategy40.js
python audit_mirror_strategy40.py
```

Future structural questions: prove first-player nonloss in straight
geometry (or exhibit a winning second-player strategy); construct
a different invariant for queen geometry, with diagonal crossings
explicitly accounted for. A finite-horizon failure or a failed
candidate policy cannot establish either remaining outcome.

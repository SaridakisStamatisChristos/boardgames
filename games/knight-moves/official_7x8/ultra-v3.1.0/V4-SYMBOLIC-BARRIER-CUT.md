# Symbolic carrier-barrier cuts and coinductive safety policies

## Contract and scope

Continue the merged first-nonloss investigation (PR #38), keeping all
previous live and finite proof contracts intact. The second player can
guarantee a draw in straight geometry (PR #35). First-player nonloss
remains unproved. The objective here is to synthesize a finite closed
White policy, rather than increase finite search depth.

A barrier state is a nonterminal straight-geometry Black-turn board
where Black's carrier and every legal pass endpoint remain in Black's
home half. White goal and the previously proved roles-reversed rank
mirror base are successful terminals for the safety problem. Exiting
the barrier or a Black goal is failure of this candidate problem.
The graph omits history. Positive closed policies prove live nonloss
because any earlier threefold ends in a draw. Negative certificates
rule out indefinite preservation in this history-free safety game;
they do not rule out an earlier live repetition draw, and cannot
establish an unrestricted opening loss.

## Exact symbolic preimage

Fix a White-turn board after a legal Black move. White passes leave
block occupancy unchanged, so they preserve the barrier exactly when
Black currently cannot cross it (a White goal also succeeds). For a
White knight move from x, form the legal destination list T, length
at most eight. Each bit denotes one alternative destination y in T.
Remove the White block at x, retaining every other White block.

For each pair of Black blocks i,j, define an edge mask A[i,j]:
zero if not orthogonally aligned or if a retained White block
obstructs the open segment; otherwise set precisely the bits whose
destination is not on the open segment. For a fixed bit y, this
is exactly the legal pass adjacency graph after placing x at y.
This handles both removing an existing blocker and placing a new one.

Set reach[carrier] to all destination bits, other reach masks to zero.
Perform four synchronous rounds of

    reach'[j] = reach[j] OR union_i (reach[i] AND A[i,j]).

Induction on rounds shows each bit records precisely the vertices
reachable by a path of at most that many edges in the corresponding
graph. Any reachable vertex has a simple path of length <=4 because
there are only five Black vertices. A goal vertex is in the forbidden
half, so stopping expansion at a goal cannot change the existence
of a forbidden reachable vertex. The union of reach masks over the
lower-half vertices marks every destination that fails the barrier.
Complement within T gives exactly the safe destinations. If Black's
carrier already crossed, no non-scoring White move can repair the
barrier. Terminal Black goal yields no legal White moves.

This is an exact simultaneous classification, not a heuristic.
For up to four source groups, it uses at most ten pair masks and
four rounds of five-by-five mask propagation per group. The fixed
board uses <=8 destination bits in ordinary JS bitwise operations.
No asymptotic or wall-clock superiority claim is made. The independent
reference checks each resulting move individually.

A barrier position has a one-round predecessor witness iff for every
legal Black move the classifier finds at least one safe White reply.
One Black move with no safe reply disproves closure at that position.
This generalizes the previous adjacent-chain obstruction: legal White
moves might be unable to block a nonadjacent chain too. For example
White [19,29,41,42,51], Black [10,24,27,33,38], carriers [29,33],
Black to move, has Black move 27->40. All 11 White replies fail the
barrier and none scores; the selected Black successor has no
adjacent-only crossing. No claim of opening reachability.

## Coinductive policy synthesis

On demand, expand Black-turn barrier states. Each legal Black move
is an AND obligation; safe White replies form its OR alternatives.
A current policy chooses one reply per obligation. New successor
contexts remain pending, never assumed proved. Existing contexts may
be selected as successors, allowing cycles. When an expanded context
has no remaining reply for some Black move, mark it dead and redirect
every parent obligation that selected it. Such elimination uses only
already-dead dependencies or implicit failures. A new alternative
is selected until all alternatives are exhausted or one remains.
Failure ranks strictly increase; a negative certificate records a
Black move per context, and every White response is an implicit
failure or leads to a lower-ranked dead context. No circular
negative proof is allowed.

Periodically traverse the current root policy. If every reachable
context is expanded and all successors remain in the policy or are
successful terminals, emit its finite graph. By induction on play
length this guarantees White nonloss forever, including arbitrary
cycles. If live history repeats three times it is a draw. Pending
contexts at either resource cutoff yield unknown, with no certificate.

The independent Python checker reconstructs all legal Black actions,
checks every chosen White response, traverses the entire reachable
graph and rejects missing or unused contexts. For negative proofs it
checks all White alternatives and decreasing failure ranks. A separate
two-node cycle fixture deliberately loops for one Black pass at each
node while all other Black actions allow an immediate White goal.
Removing its second node must fail the audit.

Budgets: at most 4000 expanded and 50000 registered contexts per
query, separate from previous schemas. No depth cutoff. Statistics
are operational counters, not a proof of wall-clock or state-space
complexity.

## Executed preliminary results

Committed JS code executed in V8 against the reference engine:
four test bodies passed. Deterministic random seed 4029, 6000 nominal
board draws (excluding invalid double goals), plus Black successors
of sampled barrier states: 16936 classifications, 295964 legal replies,
246164 accepted. Of 957 candidate barrier positions, 678 passed
one-round closure, 279 failed. Of the 279 selected refuting Black
moves, 72 create adjacent-only crossing and 207 do not. This does
not assert that those 207 states have no other adjacency witness.

Controlled one-node positive and negative proofs completed. Ranked
fixture [16,19,25,34,37] vs [13,31,35,38,50], carriers [16,31],
passes the local predecessor but has a 20-context negative elimination
certificate (26 expanded, 118 registered, 25 switches).

Opening campaign:
```
move,expanded,registered,invalidated,value
pass 3->1,4000,22011,1723,unknown
pass 3->2,1000,6520,353,unknown
block 1->16,1000,6748,277,unknown
block 1->10,1000,6540,314,unknown
block 1->14,1000,6443,314,unknown
block 2->17,1000,6463,326,unknown
block 2->11,1000,6752,281,unknown
block 2->15,1000,6717,284,unknown
block 2->7,1000,6468,338,unknown
```
All nine horizontal reflection representatives attempted. Each
unknown is an exhausted expansion budget, not a proven failure.
The policy synthesis is heuristic in alternative selection and does
not promise completeness within budget. The registered graph is not
the entire game and may have unreachable speculative contexts.

CI runs the independent classifier replay, 16 closure queries,
both cutoff controls, a genuinely cyclic proof fixture, and 13
corruption controls. Artifacts retain the full classification and
proof data. No change to existing rule engines, proof formats,
thresholds, UI or unrelated games. First-player nonloss is unresolved.

## Reproduction

```sh
node --test test_barrier_cut40.js
node --max-old-space-size=4096 campaign_barrier_cut40.js /tmp/barrier-cut
python audit_barrier_cut40.py /tmp/barrier-cut/cuts.json /tmp/barrier-cut/closure.json
```

Future work: exploit the exact symbolic preimage to learn an inductive
region, rather than continue unbounded enumeration of individual
contexts. A symbolic region certificate must quantify over every
member, verify all Black moves and supply at least one valid White
response per move. The present explicit cyclic policy is a sound
fallback certificate mechanism, not itself a compact symbolic
induction over the whole board space.

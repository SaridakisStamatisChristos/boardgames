# First-player nonloss structural laboratory

## Contract

The merged rank-reflection theorem proves that Black, as second mover,
can guarantee a draw in straight geometry. Therefore White's optimal
opening value lies in [-1,0]. This campaign tries to prove the missing
White nonloss direction. It does NOT claim that result.

White seeks a closed defensive region of Black-turn positions, reached
after a White move. A round consists of **every** legal Black move
followed by **some** legal White reply. A White goal is success and a
Black goal is failure. If Black-turn region membership is lost, the
candidate policy has failed, not necessarily White's game strategy.
The roles-reversed rank-reflection theorem is a known safe base:
if White reaches a rank-paired Black-turn board with home-half carriers,
White can mirror indefinitely. Each region below contains that base
and preserves it under mirroring. The mobility theorem excludes
non-goal no-move terminals.

The finite query P(q,h) means membership and ability to preserve the
region for h complete rounds (or reach a White goal or the proven
safe base). P(q,0) requires membership unless terminal. At non-base
member positions P(q,h) is AND over legal Black moves, OR over legal
White responses. A Black scoring move refutes its branch. All legal
pass endpoints are enumerated by the reference rules. A completed
positive certificate supplies one White witness for every Black move;
a negative certificate supplies one Black witness and the auditor
checks every White move. Repetition-free board keys plus h are exact
for this finite predicate. Unknown at budget exhaustion is never
cached or certified. No existing live threshold or search contract
is changed.

A positive finite result is safe in the live game for the covered
rounds because earlier threefold adjudication is a draw, not a loss.
A negative result alone only refutes the repetition-free preservation
predicate. The independent audit also unrolls all negative traces with
exact branch-local live counts, recording draws that precede exits.
It never calls an exit a Black win.

## Candidate regions

- rank1: reconstruct the virtual rank-paired position from Black's
  five blocks and carrier, require the actual White state be exactly
  that state or one legal White move from it (turn now Black).
  Black's carrier remains in its home half; no immediate Black goal.
- dual1: same, permitting rank reflection OR 180-degree rotation
  for virtual pairing. The safe unbounded base remains rank-only.
- barrier: Black's carrier AND all its legal straight-pass endpoints
  remain in Black's home half. White's blocks can be placed freely.
- shadowK (K=1..4): barrier plus every Black block with progress >=K
  has its rank-reflected square occupied by White.

The exact initial White pass used for barrier and shadow queries is
3 -> 1 (D1 -> B1 with the repository's coordinate convention).
The rank/rotation candidate regions commute with horizontal reflection
of files; the opening is invariant under that reflection. Therefore
nine first-move orbit representatives cover all eighteen moves.
Color/row interchange transports results to either first identity.

## Executed preliminary results

Committed JS source executed in V8 against the actual engine:
four test bodies passed. With 250000 visits maximum per query:
```
region,rounds,queries,value,totalVisits,totalExplicitBranches
rank1,4,9,false,65620,105
dual1,4,9,false,49438,122
shadow1,2,1,false,219,20
shadow2,2,1,false,186,20
shadow3,2,1,false,238,20
shadow4,3,1,false,5559,96
barrier,4,1,true,75485,1805
barrier,5,1,unknown,250000,0
```
rank1 and dual1 are eliminated as candidate repetition-free closed
regions containing an official opening successor; no unrestricted
game outcome follows. Shadow results are specific to the tested pass,
not all White first moves. Barrier survives finite preservation
through the four rounds tested. The fifth-round cutoff is not a
refutation and the fourth-round result is not an induction proof.

An explicit rank1 closure counterexample has White blocks
[7,12,20,23,51], Black [2,30,41,42,47], balls [7,47], Black turn.
Black's legal knight move 2->11 admits no legal White response
restoring rank1 or delivering a White goal. This state is a legal
descendant of a paired board, not asserted reachable from the official
opening. A local closure witness is distinct from an opening result.

## Verification and next step

CI regenerates 24 queries, independently replays every quantified
branch and checks exact opening orbit coverage and proof identity.
Eleven corruption cases attack missing obligations, duplicate
contexts, illegal witnesses, missing universal responses, wrong
polarity, malformed unknown and semantics substitution. Existing
mobility census is independently recomputed. Separate live trace audit
counts region exits and early draws without weakening repetition rules.
The finite depth cap is five rounds and the query budget is 250000
visits. This is a new schema; old schemas and caps remain unchanged.

```sh
node --test test_first_nonloss_lab40.js
node campaign_first_nonloss40.js /tmp/first-nonloss
python audit_first_nonloss40.py /tmp/first-nonloss/certificates.json
```

The remaining structural obligation is to find a subset of barrier
positions with a uniform inductive reply rule, or a different closed
region including an opening successor. Candidate refinement should
focus on the cut separating Black's carrier component from its lower
half, guard mobility and simultaneous crossing threats. Bounded
success alone cannot establish closure. If no such invariant is
found, the first-player nonloss question remains open.

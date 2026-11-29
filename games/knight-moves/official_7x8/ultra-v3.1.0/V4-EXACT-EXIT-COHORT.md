# Exact scoring-exit preimage and four-threat cohort

## Contract and scope

Successor to merged PR #50. Straight geometry; Black turn at each round
boundary. All White goals must preserve the carrier barrier, and
repetition is omitted from this finite restricted predicate. P0 is the
barrier; P_h requires the barrier and either a terminal White goal or,
for every legal Black action, some legal White reply satisfying P_(h-1).
The mobility theorem from previous campaigns excludes no-move terminals.
Negative results are about this restricted history-free predicate,
not about unrestricted game loss, opening reachability, or earlier draws.

Let S be the previously proved necessary region (barrier plus mandatory
threat squares). The prior U2 permitted a relaxed scoring exit if White
had a legal pass and any goal-rank block. The new V2 requires the exact
preimage of S or an actual scoring White pass that preserves the barrier.
The root is also required to be in S. Therefore

    P2 subset V2 subset U2 subset P1 subset S.

V2 is exact for its target, not in general equal to P2.

## Exact scoring formula

For each hypothetical legal Black action, construct the post-action
formation. A graph on potential White squares has edges precisely for
straight segments with no intervening Black block. A White occupancy
variable activates its vertex. The carrier w is occupied. Define G(v,0)
to hold exactly when v is on White's goal rank, and G(v,h+1) as true
at a goal, or the disjunction over neighbors y of W[y] AND G(y,h).
A scoring route exists iff G(w,4) holds: any simple path among five
occupied White vertices has at most four edges, and any walk reaching a
goal can be shortened to a simple path that stops at the first goal.
The initial required mask may be assumed occupied when constructing G
because the entire response formula is conjoined with initial S.
An action occupying a required square is impossible under that
antecedent. If the root carrier and mandatory mask already fix four or
five squares, the remaining occupancy has at most one free variable;
the implementation computes the exact scoring cofactor by replaying
each such occupancy and disjoining the corresponding free-square atom.
For other slices, memoized bounded-walk Boolean recurrence constructs G.
Existing BDD operations and fixed-cardinality count are reused, with
unchanged caps (300000 nodes, 5000000 Boolean/restriction operations).
Original P1 and U2 APIs remain available with their original meanings.

The new buildExactExit API exposes exitCount, not robustCount or
upperCount. A completed value:true means construction completed;
value:null means unknown, no exact-exit count/evaluator.

## Local executed evidence

Committed JS code executed in V8 against the repository engine, all
four regression test bodies passed. Nine exact-exit counts:

```
B,c,w,U2,V2
50 51 52 53 54,52,1,230300,230300
1 14 24 28 31,28,3,1201,1194
10 24 27 33 38,33,29,10889,6850
13 31 35 38 50,31,16,79696,40997
21 28 40 41 50,28,3,0,0
28 29 30 31 32,30,3,8,1
14 21 30 38 52,52,1,186130,186130
7 21 28 40 52,52,1,217650,217650
7 29 30 31 32,31,3,1,1
```
U2=725875; V2=683123; difference=42752. All 1152 seeded concrete
reference checks agreed (380 V2 positive). Every one of the seven
previously preserved false positives is rejected. An independent native
explicit oracle in CI replays all 2072700 occupancies in nine slices.

## Exact P2 refinement

For slices with V2 count <=10000, enumerate the complete domain of
230300 occupancy assignments, select V2 members and evaluate exact
P2 on each. There are five such slices (indices 1,2,4,5,8), with
8046 candidates total. All positions outside V2 are already excluded
by P2 subset V2. The exact native reference independently enumerates
all assignments and evaluates P2 when the candidate count is within
the explicit refinement cap. The second native ranked solver queries
each candidate separately with a 250000-visit cap, and the independent
audit checks the candidate list against the first native reference,
both membership and exact P2 polarity. Any incomplete query fails
the exact-count campaign; a broad slice with more than 10000 V2
members has null twoCount, not a purported P2 result. This hybrid
symbolic pruning plus exact refinement is not a global P2 BDD.

## Explicit restricted refutation proofs

The unique P2 survivors from PR #50 were tested through subsequent
rounds. Exact JS proof producer, no depth increase to previous
schemas; new schema max 5 rounds / 250000 visits:

```
B,c,W,w,rounds,value,visited,entries
28 29 30 31 32,30,3 16 22 23 24,3,2,true,930,25
28 29 30 31 32,30,3 16 22 23 24,3,3,false,140,2
7 29 30 31 32,31,3 22 23 24 25,3,3,true,23727,356
7 29 30 31 32,31,3 22 23 24 25,3,4,false,174909,133
```
These exact finite proofs refute indefinite restricted barrier
preservation for both entire fixed slices (given the independently
verified unique P2 counts). Positive proofs supply a White witness
for every Black move; negative proofs supply a Black witness and
cover every legal White reply. The only implicit leaves are barrier
failure, barrier-preserving terminal White goal or horizon zero,
and the previously proved mandatory-mask failure at positive horizon.
All cached contexts include remaining rounds. Unknown is never
certified. The independent Python auditor reconstructs all legal
moves, checks every quantified edge and rejects ten proof corruptions.
No independent replay is claimed before CI.

## Complete four-threat cohort

The previous exhaustive census counted 44 statically guardable
Black formation/carrier assignments with four mandatory squares.
Using the analytic adjacency equivalence, the new native program
independently enumerates all Black formations and selects precisely
that cohort. With four forced squares, each White occupancy has one
additional square, chosen from the 47 squares outside Black and the
forced set. All nonterminal White carrier identities are considered.

An independently written local C++ prototype completed P1/P2:
44 groups, 2068 compatible occupancies (all barrier-safe), 10032
nonterminal carrier contexts. P1 true for all 10032; P2 true for
8432 and false for 1600; no unknown through round two. A deeper
five-round prototype run timed out; no full deeper local result.
The committed native campaign uses per-context budgets of 250000
visits for P1/P2, and 10000 visits per deeper round P3..P5. It
preserves the last verified true round and first false or unknown,
and stops at the first nontrue result. The independent Python audit
reconstructs all 44 groups and 10032 contexts using prior census
cardinality and independent mandatory masks; the second native
oracle independently checks all 20064 P1/P2 queries. Deeper cohort
ranks are bounded native diagnostics, not individually certified
for every context. Separate explicit proofs above are fully replayed.

## Reproduction

```sh
g++ -std=c++20 -O3 -Wall -Wextra -Wpedantic -Werror high_pressure40.cpp -o ranked
g++ -std=c++20 -O3 -Wall -Wextra -Wpedantic -Werror exact_exit_reference40.cpp -o oracle
mkdir -p evidence
node --test test_exact_exit40.js
node campaign_exact_exit40.js evidence ./oracle ./ranked
./ranked > evidence/cohort.jsonl
python audit_exact_exit40.py evidence/exact-exit.json evidence/cohort.jsonl ./oracle
```
CI additionally runs ASan/UBSan query smoke and exact invalid-input
exit checks. No previous caps, contracts, rules, gameplay, or
unrelated projects are changed. First-player nonloss remains open.
The next step is using the exact refuted regions as negative lemmas
in an invariant/closure search, or composing P1 BDDs in a common
symbolic representation for the broad slices.

# Static symbolic formation census — straight passing

## Scope

Successor to merged PR #42. Counts the static carrier barrier for every
five-square Black formation and every Black carrier in rows 4..7
(zero-based). A White occupancy is an unordered subset of k otherwise
unoccupied squares, k=0..5. These are geometric blocker configurations,
not complete live positions: White carrier identity, turn history,
reachability and the ability to get to a placement by a legal move
are not counted. For k=5 there are C(51,5)=2,349,060 candidate White
occupancies per Black formation/carrier. For k<5 these are hypothetical
guard sets, not legal five-block game states. Black carrier starts in
its own half. The barrier means no reachable Black endpoint in rows
0..3. Since Black scoring is in the forbidden half, stopping at goal
vertices cannot change this crossing predicate.

## Structural results

### Consecutive-edge reduction

In a straight pass graph, keep only edges between consecutive Black
blocks on each row and column. A clear longer segment decomposes into
clear consecutive edges; every consecutive edge is a legal segment.
Thus this smaller graph has identical crossing reachability. If there
are r occupied rows and c occupied columns, it has (5-r)+(5-c) edges.
Since rc>=5, r+c>=5, hence at most five edges. No assumption about White
placement is needed.

An adjacent edge has no interior square and can never be blocked.
If the carrier's component in the adjacent-only graph reaches the
lower half, every White layout fails. Conversely, if it does not,
put a White guard in the interior of every nonadjacent consecutive
edge (choose any such square; overlapping choices need only one guard).
There are at most five edges; this leaves only adjacent connections.
Fill any unused White slots with distinct free squares: adding blockers
cannot create a passing path. Hence **guardability by five White blocks
is equivalent to absence of an adjacent-only crossing from the carrier**.

### Universal carrier barrier

A mixed column contains Black blocks in both halves. With five blocks
there are at most two such columns. For each, consider the two closest
Black endpoints on opposite sides. Every crossing in that column
passes through this gap. If these endpoints are adjacent, no placement
can prevent every home-half carrier from crossing (the upper endpoint
itself is a possible carrier). Otherwise, place one White guard in
each gap. Horizontal passes never cross the centreline. Distinct
columns have disjoint gaps; any universal barrier must block the direct
closest-endpoint edge in each mixed column. This proves that the
minimum guard count for a universal carrier barrier is exactly the
number of mixed columns, unless an adjacent gap makes it impossible.
With zero home-half carriers the universal condition is vacuously true.
For gap sizes g_i, the exact number of k-blocker universal layouts is

    sum_{S subset of gaps} (-1)^|S| C(51-sum_{i in S} g_i,k).

### Exact counting and the two-guard census

For a fixed Black formation, let E be the consecutive edge set and
I_e the set of free interior squares of edge e. Given S subset E,
the number of k-blocker layouts leaving all edges in S open is

    f_k(S) = C(51 - |union_{e in S} I_e|, k).

If g_k(T) counts layouts whose exact open-edge set is T, then
f_k(S)=sum_{T superset S} g_k(T). Upper-set Moebius inversion
recovers g_k(T) with at most 32 masks. For each mask evaluate carrier
connectivity; sum g_k(T) over safe masks. Exact integer arithmetic,
mass conservation per formation and blocker count. No sampling or
White-layout enumeration in the native full census.

The independent native reference retains **all** aligned pairs and
uses a per-relevant-square 0/1 subset DP on blocked-edge signatures;
the count of irrelevant squares is folded in by binomial coefficients.
It uses neither consecutive-edge reduction nor Moebius inversion.
The JS variant groups identical square signatures before DP. A third
Python check enumerates relevant occupied subsets on selected formations
using the existing independent pass rule, and checks the universal
gap formula on every sampled formation.

Both full native programs were compiled with C++20, -O3, -Wall,
-Wextra, -Wpedantic, -Werror and executed locally. They agree on all
reported aggregate fields. The optimized program also checks the
two-guard bound and adjacency equivalence at every carrier assignment.
Local exact source blobs:
- formation_census40.cpp 3282579ddb766c0d56dfd9b028b316ffbbc3553d
- formation_census_reference40.cpp 04426470ae1c374057e7d61b1ede6708e995941f

```
formations=3819816
homeCarriers=9549540
impossible=201350
minGuards=[6159552,3057933,130705,0,0,0]
safeCarrierLayouts=[6159552,324801946,8370755596,140569526475,1730175616598,16645880875386]
universalImpossible=172536
safeAllHomeLayouts=[1727712,93324392,2458488200,42122728284,528118045840,5168180457440]
```

All C(56,5)=3,819,816 Black formations enumerated; all 28*C(55,4)
home-half carrier assignments covered. Across those assignments,
22,432,442,432,400 five-blocker layouts are represented and
16,645,880,875,386 are barrier-safe (74.204496%). The remaining
5,786,561,557,014 fail. This is a static occupancy census, NOT a
count of visited game positions or live winning/drawing states.

**Exhaustive computational result:** every guardable home-half
carrier assignment requires at most two White guards, and 130,705
assignments require exactly two. This stronger bound is established
by exhaustive finite formation census, not a general analytical
theorem for arbitrary board sizes or piece counts. Example Black
[1,14,24,28,31], carrier 28: zero 0- or 1-blocker solutions,
exactly two 2-blocker layouts, 35,720 five-blocker layouts.
A separate preliminary cut-subset enumeration gave identical
minimum-count histogram; no reliance on that diagnostic for CI.

## Research consequences and limits

Static defensive resources are not the central obstacle: when a
carrier is guardable, only two guards are sufficient even though
White has five blocks. But White cannot place guards arbitrarily,
cannot move its carrier as a knight, and only has one move per turn.
A legal Black move can make a formerly guardable formation unguardable
or move a required guard outside White's one-move reach. The remaining
problem is dynamic guard allocation and inductive response closure.
No first-player nonloss theorem or unrestricted opening outcome
follows. The next strategy candidate should retain a mobile reserve
and anticipate forced crossing threats, with exact legal replies
and independent cyclic policy verification.

## Reproduction and gates

```sh
g++ -std=c++20 -O3 -Wall -Wextra -Wpedantic -Werror formation_census40.cpp -o census
g++ -std=c++20 -O3 -Wall -Wextra -Wpedantic -Werror formation_census_reference40.cpp -o reference
mkdir -p evidence
./census > evidence/native.json
./reference > evidence/reference.json
node --test test_symbolic_formation40.js
node campaign_symbolic_formation40.js evidence ./census
python audit_symbolic_formation40.py evidence/native.json evidence/reference.json evidence/sample.json
```

CI also runs ASan/UBSan query smoke and rejects duplicate coordinates.
The deterministic sample uses 2048 formations and 16384 concrete
reference-rule classifications, with exact per-formation comparison
against the native query tool. This supplements, rather than replaces,
the two full native censuses. Prior live and finite proof contracts,
verification limits, gameplay and unrelated projects remain unchanged.

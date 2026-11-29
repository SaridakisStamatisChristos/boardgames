# Anticipatory threat census and composed symbolic preimage

## Contract

Successor to merged PR #47. All prior engines, proof schemas, budgets and
outcome bounds remain intact. Geometry is straight. Black carrier starts
in rows 4..7, White defends the barrier against crossing into rows 0..3.
The restricted predicate requires the barrier even for scoring White
replies. Earlier repetition is omitted. No result here establishes an
unrestricted opening loss or an unbounded strategy.

## Necessary occupancy theorem

Fix Black blocks B and home-half carrier c. For every hypothetical knight
move x->y, x in B other than c, y outside B, construct B'=(B-{x})+{y}.
If the orthogonal adjacency component of c in B' reaches a lower-half
square, put y into the mandatory set T(B,c). Record a witness x for y.

If a nonterminal barrier position omits y, Black can execute the witness
move. The resulting adjacent chain has no interior square to obstruct;
no White pass or knight move can alter Black occupancy. Consequently no
White response restores the restricted barrier. Thus every position
preserving the barrier for one full round must occupy all of T. This
argument does not prohibit a White goal abandoning the barrier in the
unrestricted game.

The native census uses a multi-source flood from lower-half Black blocks,
reusing the post-move crossing component for every unmoved home carrier.
For each fixed formation, keep consecutive collinear edges as in PR #44.
Given a required set T of f squares, count five-block White occupancies
containing T and leaving a subset S of edges open:

    0                                      if T intersects union I_e
    C(51-f-|union I_e|,5-f)                 otherwise

where the union is over e in S. For f>5 the count is zero. Upper-set
Moebius inversion yields exact edge masks, then sum over masks whose
carrier component stays home. This counts the necessary geometric
region, not the exact one-round region. White carrier identity, turn
history and actual reachability are not counted.

## Exhaustive census (locally executed)

C++20 -O3 -Wall -Wextra -Wpedantic -Werror, exact committed source blob
63e038339291d7d34f1ddb8759e8cd917824e9fa.

```
formations=3819816
homeCarriers=9549540
staticSafe=16645880875386
necessarySafe=14939653638446
staticImpossible=201350
additional formations with no necessary layout=0
guardableHistogram=[8238187,1031774,74119,4066,44]
maxGuardableThreats=4
maxExample=[7,29,30,31,32],carrier=31
```

The previous full static count is reproduced. The new necessary condition
excludes 1,706,227,236,940 static-safe five-blocker layouts. Across all
statically guardable carrier assignments, 44 need four distinct
anticipatory squares, none need more. The count is exhaustive over Black
formations and carrier choices; it does not enumerate every White layout.
Already statically impossible assignments can have more mandatory targets.
No new statically guardable assignment is eliminated in its entirety by
the combined static+mandatory count. This is a finite computational
census, not a universal bound for larger boards.

Independent Python audit queries 128 seeded formations and all nine
slice fixtures, regenerates every required target using carrier-rooted
adjacency BFS, and checks static/mandatory counts by direct enumeration
of relevant occupied subsets, with irrelevant choices counted by
binomial coefficients. This is independent sampled verification, not
a second exhaustive global census.

## Composed symbolic upper bound

Let B0(q) be the barrier, S(q)=B0(q) AND T(B,c) subset W. P1(q) is the
previous exact one-round restricted predicate. P2(q) requires a first
round that preserves the barrier and either scores White or reaches a
nonterminal P1 state. All terminal goals obey the barrier requirement.
P2 implies P1 implies S.

The new buildAnticipatory entry point composes a necessary preimage of
S: at the initial position require S. For each legal Black move, require
some legal White reply preserving B0 and S, except that a White pass
with a goal-rank White block is accepted as a relaxed scoring exit.
This last exception is intentionally weaker than actual goal reachability
but still requires a legal pass and preserved barrier. An actual scoring
pass satisfies it. A knight reply cannot score. The result U2 satisfies

    P2 subset U2 subset P1, and U2 subset S.

It is exact for this explicitly relaxed predicate, not an exact P2
solver. BDD substitution and quantification are inherited from PR #47;
mandatory target atoms are generated for each successor formation and
carrier (including changed Black carrier on pass). Original build API
and its exact P1 output remain unchanged. The new API exposes
necessaryCount and upperCount rather than robustCount. Budget exhaustion
returns unknown with no upper count/evaluator.

## Executed slice evidence

Exact committed native oracle source blob
b15c4e482f5747e00811436ca7036b132824d58d was compiled and executed locally,
explicitly enumerating all 230300 occupancies in each of nine slices.
All counts match the symbolic engine, which was executed against the
repository JS rules. Concrete sampled comparisons: 2304/2304, including
the original P1 predicate and the containment U2 subset P1. Four new
test bodies passed in a V8 assertion harness.

```
B,c,w,static,S,P1,U2
50 51 52 53 54,52,1,230300,230300,230300,230300
1 14 24 28 31,28,3,2209,2209,2209,1201
10 24 27 33 38,33,29,230300,230300,93415,10889
13 31 35 38 50,31,16,230300,230300,230300,79696
21 28 40 41 50,28,3,0,0,0,0
28 29 30 31 32,30,3,230300,47,47,8
14 21 30 38 52,52,1,230300,230300,186130,186130
7 21 28 40 52,52,1,230300,230300,217650,217650
7 29 30 31 32,31,3,230300,1,1,1
```

Total 2072700 layouts, static 1614309, S 1153757, P1 960052,
U2 725875. Selected slices are not representative of a global frequency.

## Exact two-round survivors in two slices

For B=[28,29,30,31,32], c=30,w=3, mandatory squares 22,23,24
are established by PR #47. All 47 compatible occupancies were replayed
through the exact two-round restricted predicate: just one survives,
White [3,16,22,23,24]. The eight U2 candidates include seven false
positives with fifth block on row 7 (49..55). These are explicit
negative controls for any claim U2=P2.

For B=[7,29,30,31,32], c=31,w=3, the four mandatory squares are
22,23,24,25, witnessed by Black knight moves 7->22, 32->23, 29->24,
30->25 respectively. They exhaust the four White noncarrier slots,
so only [3,22,23,24,25] is eligible. That layout survives exact P2.
All 48 mandatory-compatible layouts were checked, giving exact P2
counts one in each of those two fixed slices. The independent Python
audit regenerates their entire candidate sets and legal moves and
replays the exact restricted predicate.

No assertion of indefinite closure or opening reachability. The next
mathematical objective is to compose exact target regions across
successive formations/carriers, ideally replace the scoring relaxation
with exact pass-to-goal reachability, and use necessary masks to prune
symbolic fixed-point obligations without changing the existing
coinductive proof contracts.

## Reproduction

```sh
g++ -std=c++20 -O3 -Wall -Wextra -Wpedantic -Werror anticipatory_census40.cpp -o census
g++ -std=c++20 -O3 -Wall -Wextra -Wpedantic -Werror anticipatory_upper_reference40.cpp -o reference
mkdir -p evidence
./census > evidence/census.json
node --test test_anticipatory40.js
node campaign_anticipatory40.js evidence ./reference
python audit_anticipatory40.py evidence/report.json evidence/census.json ./census
```

CI also runs ASan/UBSan for both native programs and requires exact
invalid-input exit status 2. Original BDD cap 300000 nodes / 5000000
operations remains unchanged. Prior workflows remain required.

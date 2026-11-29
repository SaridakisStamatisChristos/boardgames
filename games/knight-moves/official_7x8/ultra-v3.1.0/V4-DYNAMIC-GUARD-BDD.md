# Dynamic guard preimage — fixed-formation symbolic BDD laboratory

## Contract

Successor to PR #44. For fixed five Black blocks B, Black carrier c in
rows 4..7, and non-scoring White carrier w outside B, the domain consists
of all five-block White occupancies containing w and disjoint from B.
There are C(50,4)=230300 such occupancies. Straight geometry, Black turn.
The predicate is restricted barrier preservation: the initial Black
carrier cannot reach rows 0..3, and after EVERY legal Black move there
exists a legal White move restoring the barrier. A White goal that
does not restore the barrier is deliberately excluded. This is not
the unrestricted nonloss predicate. No repetition history is modeled.
A completed positive count does not prove indefinite closure, or a draw.
The returned value:true means computation completed; it is not a game
value. A budget-exhausted value:null has no robust count or evaluator.

## Symbolic method and proof of exactness

Use a reduced ordered binary decision diagram with one Boolean White
occupancy variable per square. Original Black squares are fixed false,
the original White carrier square true. Exactly four of the remaining
50 variables must be true. In an intermediate Black formation, every
orthogonally aligned Black pair has a blocked-edge formula equal to
the OR of White occupancies on its interior, excluding Black squares.

For a fixed Black carrier, the barrier formula is a disjunction over
sets S of home-half Black vertices containing the carrier. Each term
requires all pass edges crossing S to its complement to be blocked.
If the carrier is confined, its reachable component supplies such an
S. Conversely, a closed S prevents any reachable forbidden vertex.
This establishes equivalence, including empty and adjacent gaps.

For each legal Black knight candidate x->y, use implication from
not-W[y] to the White-response formula for the new Black formation.
For each possible Black pass endpoint, symbolic Warshall reachability
supplies the antecedent. The initial barrier excludes lower-half
endpoints, including goals. Warshall reachability may ignore stopping
at Black goals only under this antecedent, where no goal is reachable.

The White-response formula is the OR of:
- a legal pass (some direct orthogonal neighbor of w occupied by White
  with no intervening Black block) and unchanged barrier;
- each candidate White knight move x->y: W[x] and not-W[y] and the
  barrier formula with occupancy x=false and y=true. The carrier is
  excluded as a knight source, all post-Black occupied squares are
  excluded from sources and destinations, and original Black squares
  cannot serve as White sources. Substitution occurs before fixing
  original occupancies, allowing a move into a vacated Black square.

Any pass chain has a direct first segment; such a segment is itself
a legal pass. Passing leaves blocker occupancy unchanged, so the
existence formula is exact even when White may score. This predicate
requires the barrier even for scoring replies. Conjoining all
implications with the initial barrier is precisely the one-round
preimage. Reduced ordered BDD operations preserve Boolean semantics.
Cardinality counting accounts for skipped variables by binomial
coefficients and counts four noncarrier occupancies. Integer counts
are small enough to be represented exactly by JS numbers.

Bounded construction: 300000 unique nonterminal BDD nodes and
5000000 recursive Boolean/restriction operations per slice. These
are construction budgets, not RSS/time guarantees. On exhaustion
return unknown, without claiming a count. No existing caps changed.

## Executed evidence

Eight slices, independently enumerated in C++ without BDD, graph cuts
or formula substitution. Local native source blob
9e6aa8fd83ebcfbd8c4b041409bb734b348f2d6e matches committed code.
Compiled using g++ -std=c++20 -O3 -Wall -Wextra -Wpedantic -Werror.
Exact counts reproduced by both implementations:
```
B,c,w,static,dynamic
50 51 52 53 54,52,1,230300,230300
1 14 24 28 31,28,3,2209,2209
10 24 27 33 38,33,29,230300,93415
13 31 35 38 50,31,16,230300,230300
21 28 40 41 50,28,3,0,0
28 29 30 31 32,30,3,230300,47
14 21 30 38 52,52,1,230300,186130
7 21 28 40 52,52,1,230300,217650
```
Total 1842400 layouts, 1384009 static-safe and 960051 dynamic-safe
across the eight distinct slices. These are selected examples, not
an estimate of global safe-state frequency. Exact committed JS
engine and test bodies executed in V8: 4/4 passed; 2048 concrete
reference-rule samples (1074 positive) agreed. Native enumeration
independently agrees on every slice total; pointwise comparisons to
native enumeration are not claimed for all 1842400 boards.

## Three anticipatory guards theorem for a fixed slice

B=[28,29,30,31,32], c=30, w=3. No initial Black block is in the
forbidden half, hence no static guards are required. If 22 is
empty, Black can play 31->22; if 23 is empty, Black can play
28->23; if 24 is empty, Black can play 29->24. Each creates a
carrier-connected chain of orthogonally adjacent Black blocks
reaching the forbidden half. No White move can block that chain,
since its segments have no interior squares and White cannot
move Black blocks. So every successful restricted guard layout
must contain 22,23,24. There are exactly 47 ways to place the
remaining White block. The independent native oracle counts 47
successful layouts, and the complete BDD domain check agrees
with the conjunction W[22] AND W[23] AND W[24]. All 47 are
individually replayed with the existing JS rules. CI additionally
checks the three necessary adjacency witnesses and all 47
positive layouts with independent Python rules. Thus necessity
is analytical and sufficiency exhaustively checked for this
particular slice. This is not a universal bound on dynamic guards
or an opening-reachability assertion.

## Reproduction

```sh
g++ -std=c++20 -O3 -Wall -Wextra -Wpedantic -Werror dynamic_guard_reference40.cpp -o reference
node --test test_dynamic_guard40.js
node campaign_dynamic_guard40.js evidence ./reference
python audit_dynamic_guard40.py evidence/report.json
```

CI runs independent Python sample replay, exact full native slice
enumeration, 230300-point formula comparison, and sanitizer smoke.
The next structural challenge is composition of such preimages
across changing formations and carriers, with an inductively
closed region (or counterexample). The current one-round
predicate cannot itself establish the first-player nonloss theorem.
No prior proof schemas, verification limits, UI or unrelated games
are modified.

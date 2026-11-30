# Compatible symbolic refutation families

## Scope and proof contract

Successor to merged PR #54. Preserve the existing straight-pass
closure contract: any White goal is a safe terminal, including a
goal that leaves the barrier; the reversed rank-mirror safe base
also remains valid. A compatible one-round refutation is a
negative lemma for this candidate barrier, not a proof of
unrestricted loss. The history-free predicate omits repetition;
earlier live repetition can draw. Positive one-round results
do not establish indefinite closure.

The domain of a slice fixes the five Black blocks, Black carrier
in its home half, and a nonterminal White carrier. Exactly four
other White blocks occupy distinct squares among the 50 available.
Each slice has C(50,4)=230300 layouts.

## Generalized negative families

For each candidate Black move b, let L_b denote its legality
formula and R_b the existence of a legal White reply preserving
the barrier or actually scoring. Define A_b = NOT L_b OR R_b.
The initial barrier formula is F_0. For a fixed deterministic
order of Black obligations, set F_i = F_(i-1) AND A_i.

Each family is represented symbolically by

    N_i = F_(i-1) AND NOT A_i.

Every member of N_i has the same legal Black refuting move and
no compatible White reply. The families are disjoint by
construction. Their exact cardinalities are count(F_(i-1))
minus count(F_i). An initial layout outside F_0 is separately
refuted by the initial barrier, not counted as a move family.

White scoring reachability uses the existing exact bounded-walk
formula on the post-Black passing graph, without requiring the
root mandatory-threat mask or preserving the barrier at the
goal. Non-scoring White passes must preserve the barrier and
be legal; knight replies use exact occupancy substitution.
At most four passing edges suffice for five occupied vertices.
All Black pass endpoints considered by the root barrier lie in
the home half. The known reversed rank mirror is compatible
with every one-round obligation, so cannot be refuted by these
families.

The BDD caps remain 300000 nodes and 5000000 Boolean/restriction
operations. Existing APIs retain their original semantics.
New buildCompatible returns exact robustCount only upon
completion; otherwise robustCount=null. prefixCount represents
only the completed obligations. It is not the final robust
count. For a concrete valid occupancy, classify returns false
with a Black witness if one completed obligation fails; false
with black=null if the initial barrier fails; true only if all
obligations completed and passed; otherwise null. If no initial
BDD was constructed, the classification is unknown.

No partial obligation is committed on a budget exception. The
family counts cover exact disjoint sets without needing to list
their individual boards. Counts themselves are not portable proof
certificates. The exported concrete Black witness can be replayed
against every legal White reply before use as a negative lemma.
Automatic integration into closure is deliberately deferred until
the full symbolic verification campaign passes.

## Executed local evidence

The ten slices below include the scoring escape counterexample
from PR #54. Counts obtained by execution of the committed JS
BDD engine in V8. Four targeted test bodies passed. In addition,
128 seeded concrete samples per slice agreed with the exact
rule-based classifier (461 explicit Black witnesses).

```
B,c,w,static,prefix,completed,refuted
50 51 52 53 54,52,1,230300,230300,true,0
1 14 24 28 31,28,3,2209,2209,unknown,0
10 24 27 33 38,33,29,230300,109663,true,120637
13 31 35 38 50,31,16,230300,230300,true,0
21 28 40 41 50,28,3,0,0,true,0
28 29 30 31 32,30,3,230300,2601,unknown,227699
14 21 30 38 52,52,1,230300,187702,true,42598
7 21 28 40 52,52,1,230300,217954,true,12346
7 29 30 31 32,31,3,230300,3012,unknown,227288
17 29 35 37 47,29,39,230300,38290,true,192010
```

Ten selected slices, 2303000 layouts, 1844609 initially
barrier-safe, 822578 symbolically refuted by 24 nonempty
disjoint Black-witness families, 7 completed and 3 cut off.
The aggregate is for these selected slices only, not a global
estimate or an opening-reachability assertion.

The largest single family in the tested slices has 127404
members: B=[17,29,35,37,47], c=29, w=39, Black move 17->22.
Its members exclude legal scoring escapes. The concrete
PR54 escape W=[24,25,39,44,52] survives all compatible P1
obligations despite failing the old restricted P1 predicate.

For the incomplete B=[28,29,30,31,32] slice, the completed
symbolic prefix alone eliminates 227699 of 230300 layouts.
The 2601 remaining layouts are not certified safe. For
B=[7,29,30,31,32], 227288 eliminated and 3012 remain unknown.

## Independent verification

A separate native C++20 oracle enumerates every concrete White
occupancy in every slice, explicitly evaluates each listed Black
obligation in order, and counts the first failed obligation.
It independently computes the full compatible one-round count
even for incomplete symbolic slices. No symbolic cut, BDD,
formula substitution, or symbolic mass recurrence is used.
The native full count on an incomplete slice is a separate
enumeration result, not a completed BDD.

The Python audit checks slice identity, legal obligation identity
and ordering, partition mass, native agreement, resource limits,
all 1280 seeded concrete classifications and their witnesses
using independent rules, the preserved scoring escape, and
eight adversarial corruptions of the report. CI must complete
before independent verification is claimed.

```sh
g++ -std=c++20 -O3 -Wall -Wextra -Wpedantic -Werror refutation_family_reference40.cpp -o reference
node --test test_refutation_family40.js
node campaign_refutation_family40.js evidence ./reference
python audit_refutation_family40.py evidence/families.json
```

The next mathematical objective is to compose certified family
refutations across changing Black formations and White carrier
identities, and eventually use the generalized predecessor in a
closed-region certificate. Neither a static family nor a finite
preimage establishes the unresolved first-player nonloss theorem.
No existing proof limits, live rules, or unrelated games changed.

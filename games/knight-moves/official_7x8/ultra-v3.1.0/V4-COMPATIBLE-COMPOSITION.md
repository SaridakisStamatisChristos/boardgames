# Compatible multi-round refutation family composition

Successor to PR #56. All previous rules, APIs and budgets are unchanged.
This campaign uses a hybrid exact refinement, not a global P2 BDD.
It fixes three sparse formation/carrier slices from the independently
verified PR #56 compatible P1 census. Each slice has 230300 legal
occupancies with a fixed nonterminal White carrier. The exact P1
counts 2209, 2598, 2535 are independently established in that PR.
The new native producer enumerates the entire domain, retains P1
members, and composes the exact predecessor through successive Black
formations and changing White carrier identities. Exact memo keys
contain both occupancies, both carriers and remaining rounds; scoring
and safety use separate caches. Each cache is capped at one million
entries and may be cleared without changing the answer.

## Predicate

P0 is White goal OR nonterminal carrier barrier. For h>0, a White
goal is accepted, a nonterminal outside the barrier fails, otherwise
P_h = AND over all legal Black actions of OR over all legal White
replies of P_(h-1). White scoring exits need not preserve the barrier.
The reversed rank mirror is contained in every finite P_h by the
previous invariant theorem, so no additional shortcut is necessary.
The initial barrier excludes any immediately scoring Black pass.
A White pass graph may be traversed without stopping at a goal for
an existential query: if any goal is reachable, the path prefix
ending at its first goal is legal and succeeds, so no other reply
needs examination; otherwise no goal is encountered. The independent
oracle uses the goal-stopping endpoint generator instead.

For each P1 root failing P2 the native producer emits the first
legal Black action whose every reply fails P1 in the successor
formation. Grouping by that action yields disjoint families:
each family shares a first refuting action, with concrete successor
refutations checked independently. This is exact cross-formation
composition on a sparse domain, not a symbolic generalization over
all possible successor occupancies. No performance superiority
claim from call counters.

Scoring subproblem uses the same recurrence with non-goal horizon
zero false. It proves White can force a goal while preserving the
barrier at all earlier round boundaries. Negative ranks refer to
the restricted predicate, not unrestricted game losses. All
history-free positive certificates guarantee live nonloss, because
an earlier threefold adjudication is a draw. The bounded scoring
policies reach a goal in at most four plies absent such adjudication.
None of the slices is claimed reachable from the official opening.

## Local native prototype results

Standalone native prototype compiled with C++20 and executed:
```
B,c,w,P0,P1,P2,P3,P4
1 14 24 28 31,28,3,2209,2209,1202,not-run,not-run
28 29 30 31 32,30,3,230300,2598,28,3,3
7 29 30 31 32,31,3,230300,2535,43,18,16
```
Three complete P2 slices: 690900 possible occupancies, 7342 P1
members, 1273 P2 members and 6069 P2 failures in 33 common-action
families. The first slice is not evaluated beyond two rounds.
The latter two slices have 71 P2 members, 21 P3 members and 19
P4 members. Among those 19, nine force a White goal in one round
and seven in two rounds. The other three have no compatible
bounded scoring policy at depth <=4, but the existing coinductive
solver generated closed policies with 4,9,3 contexts respectively.
The exact committed JS scoring producer and closure engine generated
all 19 positive certificates locally in a V8 harness: 44 branch
contexts and 2162 edges. Four regression bodies passed.
The native prototype ran locally as separate P2, P3, P4 and
scoring queries; the committed combined native program and
independent reference must reproduce those counts in CI.

For the last two slices, all 19 P4 survivors have an indefinite
nonloss policy under the compatible barrier contract. All others
fail the finite candidate predicate by P4 (or earlier). Thus,
subject to the independent census and replay gate, this completely
classifies the history-free compatible safety game on those two
fixed slices. It does NOT classify the unrestricted game or
history-dependent outcomes outside that candidate region.

## Verification

Producer cap: 50 million evaluations per slice per solver (safety
or scoring), exact campaign fails rather than reporting an incomplete
count if exceeded. Independent no-cache oracle cap: 10 million
recursive visits per concrete query; cap failure likewise blocks
acceptance. The oracle checks every listed P1 candidate, all ranks
through the requested horizon, and every common-action P2 witness.
Distinct candidate count equals independently certified PR #56
P1 cardinality, establishing coverage of each slice. Independent
Python audit checks the native counts, identities, witness groups,
77 deterministic concrete P1 samples, every scoring DAG and every
closed policy including imported lemma forests. Eight scoring-proof
corruptions are rejected. No prior proof limits are modified.

Reproduce from the version directory:
```sh
g++ -std=c++20 -O3 -Wall -Wextra -Wpedantic -Werror compatible_composition40.cpp -o compose
g++ -std=c++20 -O3 -Wall -Wextra -Wpedantic -Werror compatible_composition_reference40.cpp -o oracle
mkdir -p evidence
printf '1 14 24 28 31 28 3 2\n28 29 30 31 32 30 3 4\n7 29 30 31 32 31 3 4\n' | ./compose > evidence/census.jsonl
node --test test_compatible_composition40.js
node campaign_compatible_composition40.js evidence/census.jsonl evidence
python audit_compatible_composition40.py evidence/census.jsonl evidence/policies.json ./oracle
```

Next research target: connect certified safe slices to opening-reachable
formations by backward predecessor expansion or discover a wider
inductive region. The official opening outcome remains unresolved.

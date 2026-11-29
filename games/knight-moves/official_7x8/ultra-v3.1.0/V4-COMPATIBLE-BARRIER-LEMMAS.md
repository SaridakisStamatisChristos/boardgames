# Compatible negative lemmas for coinductive barrier closure

## Scope and semantic correction

Successor to merged PR #52. The old coinductive closure solver accepts
any White goal or the proved reversed rank-mirror base as a safe
terminal. The newer exact finite barrier ranks require White goals
to preserve the barrier. A negative restricted rank therefore cannot
be imported into the old closure solver without additional proof.
The original closure predicate, including scoring escapes, is retained
without change. Negative closure certificates still refute only the
history-free candidate barrier, not unrestricted game nonloss.
Earlier live repetition may produce a draw.

Concrete counterexample to transferring restricted lemmas:
White [24,25,39,44,52], Black [17,29,35,37,47], balls [39,29],
Black turn. Black knight 17->22 leaves no White reply preserving
the barrier, yet White can pass 39->25->24->52 and score.
The restricted one-round predicate is false; the compatible
one-round probe is not refuted. Independent rules replay verifies
every Black move has some safe reply for that one round, and the
specified scoring escape is legal. No indefinite claim follows.

## Algorithm and soundness

A new opt-in refuter uses the exact symbolic cut classifier
(PR #42) for all safe White replies. For each nonterminal
Black-turn context, one legal Black move whose every White
reply is an implicit failure or an already certified negative
context suffices to prove a negative lemma. Scoring and mirror
safe terminals can never be negative. Each new lemma receives a
strictly increasing rank when its dependencies are complete.
A state's first certified negative witness is immutable, even
if the same board recurs at another remaining horizon. Thus
negative dependencies are acyclic. The independent checker
regenerates all legal White replies, not the classifier's list.

Finite lookahead h is a search-control mechanism only. Previously
certified dead contexts may be used at any h; a negative answer
is a sound indefinite restricted refutation. A positive probe
does not certify closure, and its horizon is not reported as an
exact failure rank. Budget exhaustion returns unknown; neither
positive nor unknown probes alone authorize elimination.

The optional fail-first order visits Black moves with fewer safe
White alternatives first. An empty safe-reply set suffices
without enumerating the remaining Black moves. Sorting changes
search order, not quantified legal semantics.

When closure expands a pending node, it may probe this refuter.
If a complete negative DAG is obtained, its exact contexts are
imported in dependency order. Previously expanded nodes are
counted once; newly imported pending nodes consume expansion
budget, and new registrations consume state budget. If the
entire import cannot fit, no part is imported. Existing dead
dependencies precede all new closure ranks. Normal invalidation
propagates through selected parent edges. The old closure proof
schema and independent verifier still apply to completed roots.
Every imported lemma forest is separately emitted and replayed
even when the opening query returns unknown.

Default lemmaRounds=0 preserves old search behavior and proof
shape. Optional lemmaRounds=1..4, lemmaVisits<=250000,
lemmaPressure=false/true. The separate refuter retains at most
4000 completed negative contexts. Existing closure budgets
(expansions<=4000 and states<=50000) and all prior proof caps
are unchanged. The visit counter measures nonterminal recursive
lookahead calls not already certified dead; it does not count
each classifier operation. Closure classification counters do
not include lookahead classifier work. No wall-clock speedup
or lower total work claim is made from those counters.

## Executed local evidence

Exact committed JS sources executed against the repository engine
in V8. Four new test bodies and the complete 18-query closure /
3-probe campaign passed, with 4360 imported forest entries
(including separate runs and overlapping contexts). Report
generated in memory, 539314 bytes. Independent Python replay
of the full report is a CI obligation, not yet claimed locally.

Previously unique restricted P2 survivor:
W=[3,16,22,23,24], B=[28,29,30,31,32], balls=[3,30].
Under the broader closure contract, a three-round lookahead
also constructs a complete negative certificate:
- Default order: 648 lookahead visits, 495 reachable proof contexts.
- Fail-first order: 80 lookahead visits, 47 reachable proof contexts.
Both are imported as ranked closure proofs. This eliminates
this particular state for the compatible barrier contract;
it does not establish that the entire broader formation slice
is refuted.

Other prior survivor W=[3,22,23,24,25], B=[7,29,30,31,32],
balls=[3,31]: three-round compatible probe not refuted; four-round
probe hits 4000-negative-context cap. Unknown, not a transfer
of the restricted four-round result.

Opening successor pass 3->1, equal closure expansion budget 400:
```
lemma rounds,registered,invalidated,imported,result
0,2515,168,0,unknown
1,2515,168,162,unknown
2,1275,320,320,unknown
```
The two-round probe uses additional lookahead computation.
Counts are not equal-work performance measurements.

All nine opening reflection orbits:
```
move,expanded,registered,invalidated,imported
pass 3->1,4000,22600,1628,805
pass 3->2,1000,5632,443,441
block 1->16,1000,6748,277,222
block 1->10,1000,5894,412,355
block 1->14,1000,5452,465,415
block 2->17,1000,6312,343,295
block 2->11,1000,6618,296,233
block 2->15,1000,6717,284,226
block 2->7,1000,6015,396,344
total,12000,71988,4544,3336
```
All nine unknown at the expansion budget. Each refuter reaches
its 4000-context cache cap; further closure work proceeds with
ordinary search or previously proved lemmas. Registered contexts
and imported entries are sums over separate queries, not globally
unique positions. No opening outcome interval changes.

## Reproduction and verification

```sh
node --test test_barrier_lemma40.js
node campaign_barrier_lemma40.js evidence
python audit_barrier_lemma40.py evidence/lemma.json
```

The independent checker verifies every imported forest's exact
state identity, legal Black witness, universal White alternatives,
strict rank decrease, implicit terminal polarity, old closure root
proofs, all opening identities and budgets. Eight tamper controls
attack missing/duplicate lemmas, illegal witnesses, duplicate/
out-of-range rank, incorrect import count and corrupted old proofs.
The scoring escape specifically guards against semantic drift.
Original CI workflows remain intact. Next research should improve
lemma selection/retention or use certified compact generalizations,
not reinterpret restricted failure as a game loss.

# KM4-10 — Tactical proof acceleration

KM4-09 found that the shared DAG was substantially slower than tree PNS
on the measured opening workload and established no new opening bounds.
This successor retains the ordinary tree-PNS certificate format and
changes search rather than the rules or the trusted verifier.

## Exact shortcut

For a nonterminal position with at least one ply remaining, a legal
pass to the mover's goal row produces an immediate terminal loss for
the next player. It proves both W=true and N=true at the original node.
Only this explicit child is allocated. No omitted alternative can
invalidate either existential statement; a universal negative proof
cannot use this abbreviated child list. The original verifier still
requires all legal children for a false threshold. Goal adjudication
takes precedence over repetition, but the original node must itself be
nonterminal under the complete history.

During ordinary expansion every legal child is allocated. If a child
is nonterminal and has at least one remaining ply, the same shortcut
may eagerly close an immediate reply. Repetition draws are never
expanded. A forced loss still requires every legal reply to be proven
winning for the opponent. Every allocated terminal witness counts
against the strict node limit. Horizon-zero nodes are never expanded.

## Configurations

* baseline: unchanged KM4-05 tree PNS.
* shortcut: immediate goal witness and eager one-ply replies, original
  unit proof-number initialization and root goal preference.
* guided: same exact shortcut, positive finite initial proof/disproof
  weights from relative sphere/frontmost-block progress, tie-breaking
  by progress, and alternating active root goals.

Guidance is only a search heuristic. Neither weight nor progress can
create a zero or infinite proof number at an unresolved leaf. No
heuristic label, cutoff, or move ordering is accepted as a certificate.
Eager replies can spend budget on branches a lazy search would avoid;
guided ordering can be worse than natural ordering. Both are measured
against baseline rather than assumed beneficial.

## Reproduce

    node --test test_tactical_pns40.js
    node campaign_tactical_pns40.js /path/to/output
    python audit_proof_number40.py campaign /path/to/output/proofs.json

Both geometries, the permanent repetition counterexample, tight budgets,
terminal precedence, all global symmetries and certificate mutations
are included. The campaign uses the deterministic 18-query tactical
corpus at depth two (100 and 5,000 nodes) plus 20 official opening/orbit
queries at depths eight and twelve (20,000 and 60,000 nodes). Each
query is evaluated in all three modes. Branch depths are local to the
queried position. The original Python verifier independently replays
all results and checks depth-two outcomes against exhaustive minimax.
Full proofs and raw metrics are retained. The campaign is not a new
opening solution claim or a guarantee of higher proof coverage.

The stable game, earlier research algorithms, and earlier CI gates
remain untouched. Persistent search and larger-domain mathematical
bounds remain future research. No SOTA or 95% coverage claim is made.

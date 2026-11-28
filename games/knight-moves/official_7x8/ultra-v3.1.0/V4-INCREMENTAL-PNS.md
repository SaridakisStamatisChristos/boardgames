# KM4-11 — Persistent incremental tree proof-number search

## Objective

KM4-10 improved tactical proof efficiency at small budgets but still
established no opening result. This milestone preserves bounded search
work across sessions instead of repeatedly rebuilding the tree.

## Checkpoint contract

One checkpoint represents one exact input history, fixed horizon (0..12),
and search mode. Node budgets can grow monotonically to 200,000. A larger
horizon is a different query, not an implicit continuation.

A saved tree consists of breadth-first ordered legal move edges, shortcut
and budget-block flags, not terminal labels, proof numbers or active flags.
A SHA-256 envelope and source fingerprint bind the format and the exact
implementation. Restore validates the complete input history, reconstructs
each child by applying its legal move, requires every legal reply in an
ordinary expansion, and permits a one-child shortcut only for a legal
immediate terminal goal. It checks ordered child IDs, rejects unused
records, verifies horizon and node limits and validates each blocked
frontier against remaining budget. Proof numbers, active flags, terminal
labels and allocation counts are rebuilt bottom-up. A forged numerical
label cannot act as proof.

At a fixed budget, an interrupted search resumed at an iteration boundary
has identical topology and search decisions to an uninterrupted run.
When growing a budget, previously blocked nodes are reactivated and
propagated; the resulting search ordering may differ from a fresh search
at the larger budget. Every certified outcome must nevertheless agree.
Already allocated nodes are not discarded. An eager reply that was not
allocated at the earlier cap may later be explored normally.

Checkpoint writes use the existing same-directory atomic replacement.
An interruption before publication leaves the preceding checkpoint intact.
This is a process-restart design, not a guarantee of persistence through
power loss (directory fsync is not provided by io_guard), a concurrent
writer protocol, or a malicious-file authentication scheme. One writer
per checkpoint. Source changes require a fresh campaign. File size is
capped at 128 MiB on load/save; transient memory and I/O buffers are not
hard-capped. The finite tree is still resident in memory.

All published outcome certificates use the existing KM4-05 format and
independent Python verifier. Unknown is not a proof of draw. The
checkpoint itself is a search state, not an independently certified
game outcome. No depth growth, distributed search, or unbounded proof
strategy is claimed.

## Commands

    node --test test_incremental_pns40.js
    node incremental_pns40.js start checkpoint.json input.json 12 5000 guided
    node incremental_pns40.js resume checkpoint.json 20000
    node incremental_pns40.js inspect checkpoint.json
    node campaign_incremental_pns40.js /path/to/output
    python audit_proof_number40.py campaign /path/to/output/proofs.json

The benchmark uses two tactical-history queries and four opening/first
block queries across both geometries and two tactical modes. It compares
a growing-budget search against independent fresh starts at each rung.
Opening root horizons are twelve, first-move query horizons eleven.
The final allocation count is compared with the sum of fresh allocations;
this is retained work, not necessarily an elapsed-time speedup. Report
search, checkpoint save/reload time and bytes separately. Exact outcome
certificates are independently replayed and depth-two cases compared
against exhaustive threshold minimax. Final checkpoints and raw results
are retained by CI. The original engines and playable release are intact.

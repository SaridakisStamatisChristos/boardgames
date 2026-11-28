# KM4-03 — External-memory board graph

Correctness-first implementation using Node 22's built-in SQLite. No external
services, dependencies, game UI changes, history-aware claims, or solving claims.

## Storage and invariants

- Exact packed position IDs are SQLite INTEGER values (< 2^53); on-disk SQLite
  records store integers in binary. Logical 64-way partition key is floor(id/2)
  mod 64; states and forward edges use composite clustered primary keys.
  This is logical partitioning in one file, not yet independent physical shards.
- Unique dense discovery sequence is the BFS queue; the persistent cursor
  identifies the next unexpanded state. Root order and engine move order are
  deterministic. Roots and successor orbits are deduplicated exactly.
- Each transaction commits a bounded batch of up to 128 expansions, all newly
  discovered nodes, forward and reverse indexes, terminal labels, and cursor.
  FULL synchronous rollback-journal mode gives atomic publication and recovery
  under SQLite's filesystem assumptions. No separate mutable checkpoint file.
- Every distinct legal successor is stored, including edges to undiscovered IDs.
  Closure requires no pending nodes AND no missing targets. No draw is inferred
  by this exploration module, even when closed.
- The SQLite cache is configured for approximately 4 MiB, temp storage on disk,
  mmap disabled. A batch and one legal successor set are the only transient
  graph structures. SQLite/Node allocator overhead is not a hard RSS cap.
- maxPages limits logical database pages, not rollback journal, filesystem
  overhead, or total disk usage. Leave space for the journal. State count,
  depth, batch and invocation expansion limits are explicit. SQLite full errors
  roll back uncommitted changes. The configuration is immutable for a database;
  larger bounds require a new campaign.
- Configuration SHA-256 covers ordered canonical roots, limits, and hashes of
  the engine, quotient, packed codec and producer source. Physical checks on
  open plus independent replay detect structural and semantic corruption.
  A valid but maliciously rewritten entire database is not authenticated.
- SQLite transactions serialize writers; do not mutate the database externally.
  Before trusting or resuming externally supplied data, run independent audit.
  A graph is board-only; repetition history is deliberately excluded.

## Run

Node 22.13+ and Python 3.11+:

    node --test test_external40.js
    node campaign_external40.js /path/to/fresh-output
    python audit_external40.py /path/to/output/queen-20000.db

For direct bounded exploration:

    node external_cli40.js graph.db roots.json 4 20000 1000 262144

roots.json is an array of ordinary engine state objects. Arguments are database,
roots JSON, depth, state limit, maximum expansions this invocation, max pages.
Reuse identical roots and limits to resume; only the per-invocation budget may
change. The CLI audits any existing graph before resuming and the result after
closing. It is intentionally expensive; the programmatic API supports explicit
audit scheduling for trusted local runs.

## Evidence contract

The campaign runs 1k/5k/20k budgets for both geometries and compares aggregate
graph results against both existing implementations. Python independently
decodes, canonicalizes, generates legal transitions, and checks exact BFS
discovery sequence, all edges (including missing targets), terminal labels,
and closure. Tests also compare exact state and edge sets against a JS
reference traversal, exercise symmetry, duplicate roots, actual child-process
exit mid-transaction, rollback, corruption, and database page exhaustion.

Campaign measurements are emitted as JSON; peak RSS is per isolated Node process
in KiB (Linux CI), including runtime; disk bytes are final database bytes
including indexes, excluding transient journals. Bytes/state and bytes/edge
are two normalizations of the same total storage, not additive. Disk runtime
includes a checkpoint/reopen but not separate Python audit. No performance
superiority is assumed. The CI logs are authoritative for observed results.
Physical sharding, disk retrograde labels, history-aware solving, portable
power-loss testing and coverage certification remain future work.

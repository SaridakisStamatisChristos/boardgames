# KM4-04B — Physical shard rank-round propagation

## Contract and architecture

The input is a quiescent, complete explored prefix of the KM4-03 board graph
(not necessarily closed). The graph is immutable and its SHA-256 binds the
campaign. Each canonical position belongs to exactly one physical SQLite
database by floor(id/2) modulo the shard count. Each shard stores only its own
labels and reverse edges whose child it owns. The original graph is needed
for initialization and independent verification, not propagation.

A rank-r frontier emits exactly one notification per distinct predecessor edge,
including local messages. A loss notification proves its parent a win at rank
r+1; otherwise a win notification discharges one universal obligation. Missing
successors remain obligations forever. FIFO reference ranks are reproduced by
rank-synchronous barriers, although equal-rank witnesses may differ.

Each source writes one durable directory containing per-destination ordered
JSONL files and a manifest with exact SHA-256, byte and row counts. Empty
batches and source manifests are mandatory. The coordinator can proceed only
after every source has published its round. A shard applies the complete
incoming round in a single SQLite transaction and advances its checkpoint
atomically. Replaying a committed round is a no-op. Independent processes
own separate databases; there is no shared writable SQLite queue.
A partially completed barrier is recoverable: the coordinator resumes from
the minimum shard round, reuses published batches, and advances only shards
that have not already committed. An empty global frontier is termination;
a draw additionally requires original graph closure.

## Execution

Python 3.11+ and Node 22.13+ for building the input graph:

    python sharded40.py graph.db campaign --shards 4 --workers 4 --rounds 1000
    python audit_sharded40.py graph.db campaign
    python -m unittest -v test_sharded40
    python campaign_sharded40.py /path/to/fresh-output

The CLI independently verifies a completed result before publishing it.
Use the same graph, campaign directory, shard count and resource limits to
resume. A round limit is per invocation. One coordinator, one writer per
shard, trusted local filesystem. Each shard can also run isolated commands:

    python sharded40.py prepare graph.db campaign 4
    python sharded40.py init graph.db campaign 0
    python sharded40.py emit campaign 0 0
    python sharded40.py apply campaign 0 0
    python sharded40.py status campaign

To run on separate hosts, transfer the identical manifest and immutable
source graph for initialization, then exchange complete published bundle
directories, never in-progress temporary directories. Each destination
requires all sources for the round. The final audit requires the complete
graph, all shard databases and all transcript directories. Automatic network
transport, distributed coordinator election and physical multi-host validation
are NOT part of this milestone. Local separate-process execution is tested.

## Limits and assurance

The cache target is 4 MiB per SQLite connection, not a hard RAM cap.
Physical shard page count and per-source bundle payload byte budgets are
explicit; transaction journals, manifest overhead, temporary files and
accumulated transcript bytes are not covered by a single global disk cap.
Initialization and each incoming round are atomic transactions; crashes
inside a round may redo that round. Orphan temporary artifacts can remain
after hard process death; they are never consumed as published batches.
Filesystem durability assumes atomic same-filesystem rename and SQLite's
synchronous guarantees; directory fsync is used on POSIX. The worker protocol
assumes trusted producers, not Byzantine or hostile peers. SHA-256 detects
accidental corruption, not an attacker able to rewrite data and manifests.

The independent auditor checks the original graph via Python rules replay,
physical ownership, strict proof ranks, witness and universal obligations,
unresolved fixed point, global termination and every message against the
original graph and final frontier. It rejects missing or invented messages.
The proof is board-only; repetition history is excluded.

CI tests both geometries, shard counts 1/3/5/8, empty shards, incomplete
barriers, process exits before/after commit, duplicate delivery, missing and
corrupted messages, wrong provenance, byte limit and tampering. Scaling
campaigns compare one and four shards over 1k and 5k state graphs for both
geometries, retain raw timings and bytes, and compare exact labels/ranks to
KM4-04A. No performance superiority, formal verification or full-game
solution is claimed. Coverage certification remains open.

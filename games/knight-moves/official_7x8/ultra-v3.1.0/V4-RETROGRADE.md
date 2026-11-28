# KM4-04A — Resumable disk retrograde reference engine

## Contract

Input is an independently replayable KM4-03 graph whose exploration cursor
equals its state count. This may be a truncated graph. The graph remains
immutable during analysis; do not externally mutate its tables. No gameplay
code changes. No live threefold-repetition claims.

Output is a persistent board-only proof ledger. Terminal states receive rank
zero. A nonterminal win has a losing successor with a smaller rank (witness
stored). A nonterminal loss requires every distinct successor to be a proven
win, including successors outside the discovered set (which remain unknown
and therefore prevent loss). Its rank is one plus the largest child rank.
A rank is a certified bound, not a claim about optimal live-game length.
An unknown is not a draw unless exploration is closed and all propagation
has completed. In that case the residual subgraph is a board-only drawing
region under infinite-play-as-draw semantics.

## Architecture

SQLite stores all labels, remaining universal obligations, ranks, witness IDs
and unique FIFO events. Initialization walks the discovery sequence in
bounded chunks. Propagation processes one predecessor per unit, via the
existing reverse index and keyset cursor. Even a high-indegree position
can be interrupted without materializing its predecessor set. Each transaction
atomically updates labels, queue and cursor. An invocation may stop mid-event,
and the next invocation resumes without duplicate or lost notifications.
The queue starts with terminals; newly proven states append exactly once.
Ranks are nondecreasing in the FIFO queue. For a state still unknown, the
remaining count is the outdegree minus processed winning-child notifications.
A losing-child notification resolves an unknown parent as a win immediately.

Multiple local processes can share the same database and execute bounded
transactions. SQLite serializes writers; this is a restart-safe local worker
coordination reference, not a distributed multi-host algorithm or a parallel
speedup claim. A real shard-owned asynchronous message transport and global
termination detection are deferred to KM4-04B. SQLite cache is configured
for approximately 4 MiB, not a hard RSS cap. The page limit covers the entire
database but not journal or filesystem overhead. No additional dependencies.
Resource exhaustion must roll back uncommitted changes.

Provenance binds exact graph configuration, producer source hash, state count
and page budget. Reopening rejects changed provenance. Independent graph replay
detects semantic graph corruption; independent proof audit checks the initialized
prefix, event sequence, partial predecessor cursor, terminal proofs, strict
rank decrease, universal obligations, processed winning-child counts, and
completion/closure. It does not trust the producer's labels or counts.
Assumes a trusted local filesystem and no concurrent out-of-band mutation.
It is not a cryptographically authenticated database.

## Commands

Requires Node 22.13+ and Python 3.11+.

    node --test test_retrograde40.js
    node campaign_retrograde40.js /path/to/fresh-output
    node retrograde_cli40.js graph.db 100000 524288
    python audit_retrograde40.py graph.db

The CLI audits the committed prefix before and after the requested work.
The same graph database and page budget must be reused to resume. The
programmatic API allows explicit audit scheduling for trusted workloads.

## Evidence contract

Tests compare exact per-position labels and ranks with both in-memory
engines, test actual process exits before and after commit, resume, tampering,
invalid budgets, terminal closure, incomplete graph rejection and three local
worker processes. Four campaigns exercise 5k and 20k states in both geometries.
The campaign compares complete certificates and counts and independently
audits the graph and proof ledger. It records timings, final graph and
database sizes, and isolated worker peak RSS. Disk RSS includes graph
construction; reference/packed runtimes include construction and solving.
Retrograde-only time is separately reported and is not directly comparable
with end-to-end baseline timings. No global solution or distributed scaling
claim. CI logs and retained summary are evidence; no unexecuted numbers.

# KM4-07 — Reproducible large-scale certified solving campaigns

## Scope

Two distinct problems are measured, never conflated:

* Board-only quotient graph exploration and disk retrograde analysis.
  Every generated successor, including missing targets, is recorded.
  Root results are board-only results under unlimited-play semantics.
* Bounded live-history solving, using the dual-threshold PNS and exact
  history-reduced DAG engines. Every resolved result is independently
  replayed; unknown is not a draw or an opening solution.

The deterministic corpus contains official opening positions, seeded
legal trajectories, tactical positions, and the permanent same-board
different-history regression. Tactical roots are intentionally enriched
for short proofs; this is not an unbiased sample of the whole game.
Canonical duplicate graph roots are removed. Live queries retain their
original complete histories. Root identities, geometry, budgets, source
file hashes and all planned cases are immutable in the manifest.

## Presets

| Preset | Graph limit per geometry | Live depth / node limits |
|---|---:|---|
| smoke | 300 | 2 / 5,000 |
| ci | 50,000 | 4 / 10,000; 5 / 30,000 |
| extended | 50,000 and 100,000 | CI ladder plus 6 / 100,000 |

Each graph uses depth five and an explicit page cap. A limit is a maximum,
not an assertion that the state count is attained. Each live query is run
with both engines at each ladder rung. Their respective budgets count
allocated nodes or evaluated contexts, not identical computational work.

## Run

From the game directory, with Python 3.11+ and Node 22.13+:

    python certified_campaign40.py out/queen --geometry queen --preset ci
    python certified_campaign40.py out/straight --geometry straight --preset ci
    python certified_campaign40.py out/queen --verify

Use --max-cases N to execute at most N new cases per invocation. Resume
by reusing the exact same arguments and directory; the previous completed
case is checked by digest and by semantic replay, not trusted blindly.
Unpublished board cases reuse the SQLite graph and retrograde checkpoints.
Unpublished live cases restart from scratch. One coordinator per output
directory; parallel campaigns require different directories.

Each case writes a job manifest, the graph database or live proof JSON,
and an atomically published result JSON containing independent verification
and measured telemetry. The cumulative summary is atomically rebuilt.
Source changes require a new campaign directory. A missing or corrupt
published artifact causes a failure rather than a silent recomputation.
This is accidental-corruption detection, not a cryptographic signature
against a malicious filesystem owner.

The verifier independently regenerates the source graph and checks all
retrograde proof obligations, root identity, rank histogram and missing
edges. Live proof audits independently replay the original rule history.
The summary rejects conflicting certified outcomes across engines/budgets.
Repeated experiments are not globally distinct states or certificates;
distinct certified live queries are counted separately.

## Evidence and limits

The separate campaign workflow runs both geometries on independent runners
and preserves the complete proof databases, proof JSON, manifests, per-case
telemetry and summary. The existing proof laboratory remains unchanged.
CI is evidence for its executed preset only; the extended preset is
available but is not claimed to have run. Timings are isolated-worker wall
times including checkpoint operations where indicated; RSS is process
peak memory (KiB on Linux), not hard memory enforcement. Independent audit
cost is excluded from solver timing. Graph construction and proof search
are bounded by explicit state/node/page limits; journal and artifact disk
space are additional. No network distribution, formal verification, 95%
coverage certification or full-game solution is asserted.

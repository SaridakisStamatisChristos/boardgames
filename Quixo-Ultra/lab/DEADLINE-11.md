# Engine Laboratory 11 — deadline-controlled candidate selection

## Evidence and selection
Lab 10 ([run 46258067451](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46258067451), merged at de6c9b232c97e84b28f4f40cea7c7d7e06a2e418) passed 43,984 immediate-win comparisons, 49,482 frontier comparisons, 87,968 cache comparisons, 401 exact checks and 1,848 tactical searches. Lazy and Paired were behaviorally identical under the tested budgets, solving 131/132 at 10,000 charged units versus Shallow 130/132; all reached 132/132 at 45,000. Paired had a small matched-depth timing advantage in win mode, but uses an extra 40 KiB lookup array. Select Lazy Win for the next experiment on memory/complexity grounds, not proven playing-strength superiority. Remove the unused paired table from the isolated candidate. Preserve all prior engines and negative results.

## Deadline contract
Derived from frozen lazy-frontier.js blob 587051eceb0d1cc2c3e45f219daa7c14cba22ed7. With no deadline, static and win mode must reproduce the frozen lazy engine (apart from added telemetry). A finite nonnegative duration uses a monotonic clock, default performance.now(). Poll before each search-node entry, charged tactical operation, root move and iteration commit. When the clock reaches the deadline, abort the unfinished pass; return the last completed pass, or the precomputed legal static fallback if none completed. Immediate root wins remain certified at depth 1 even at zero duration. Retain the independent work ceiling and depth limit. No partial tactical cache answer may be committed. Report stop reason, clock checks and all committed passes.

This is cooperative timing, not a hard real-time guarantee. Root preparation, bounded synchronous operations, allocation and runtime pauses can overrun. Record actual measured elapsed time and every overrun. Do not equate time target with actual CPU consumption.

## Prespecified evaluation
- Six fresh verification and twelve fresh match openings, disjoint under D4/color equivalence from all fixed Lab 01–10 corpora. Seeds 0x514c1701/02 and 0x514c1801/02/03; replay every opening with reference rules.
- Static and win modes: compare untimed behavior to frozen Lazy for five work caps. Verify every published search iteration against independent full-window root minimax with the corresponding leaf contract. Use deterministic synthetic monotonic clocks to force expiry at seven deadlines (0, 1, 16, 128, 1024, 4096, 10000000 ticks); repeat each and verify no incomplete pass replaces the committed move. Test budget-first stop, invalid durations and clocks, terminal boards and legal fallback.
- Forty-eight fresh competitive games, Lazy Win versus Static Shallow under the **same controller**, twelve openings, both colors, two target durations (10 and 30 ms), depth cap six, work cap 150,000, game cap 128 plies. Warm up both modes and counterbalance color/time order. Replay every move with the independent array rules. Preserve actual wins, losses, unresolved results, recurrence, completed depths, work, stop reasons and timing overruns. No artificial draw adjudication.
- Timing is nondeterministic on shared CI hardware; twelve paired opening clusters are exploratory. Static and win evaluate different horizons. Work/depth caps may bind before time expires. No automatic production promotion or broad superiority claim.

## Reproduce
Node 22.16.0:
```sh
node Quixo-Ultra/lab/deadline-experiment.js dist/quixo-engine-lab-11.json
```
Archive complete traces, reference hashes and all positive/negative outcomes. Production gameplay and previous verification gates remain unchanged.

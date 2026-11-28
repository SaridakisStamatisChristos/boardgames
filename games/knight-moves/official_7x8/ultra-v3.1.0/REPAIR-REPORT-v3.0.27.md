# KnightMoves Ultra v3.0.27 — Engine Tournament Laboratory

## Scope and implementation

Adds an offline Node.js tournament CLI, eleven engine profiles, timed and fixed-depth controls, round robin and paired color-swapped openings, symmetry-index opening exclusion, exact game replay, atomic per-pair checkpoints and resume, source/runtime manifest, recomputable W/L/D and cap statistics, score, pairwise Elo estimates, paired sign-test and conservative Hoeffding intervals. Promotion is reported but never applied automatically. No native/WASM/game rules/UI logic was changed; only HTML version labels, documentation and npm metadata changed in the existing game.

## Executed pilot (final source)

Configuration: native, strategic, nnue; four opening pairs per matchup, 12 pairs total, seed 271128, both passing geometries and starting players, 12 ms nominal per decision, depth cap 8, ply cap 100. First run stopped after three committed pairs; second resumed to twelve; a third invocation verified the summary byte-for-byte. Independent Python replay accepted all 24 games, 1,189 moves and 1,093 engine decisions. No caps or reported soft deadline overruns. Every game reached an adjudicated terminal result.

| Engine | W | L | D | Score |
|---|---:|---:|---:|---:|
| native | 14 | 2 | 0 | 87.5% |
| strategic | 6 | 10 | 0 | 37.5% |
| nnue | 4 | 12 | 0 | 25.0% |

Native vs strategic: 7–1 (paired sign p=.125); native vs nnue: 7–1 (p=.125); strategic vs nnue: 5–3 (p=.5). No promotion. A preliminary run before adding the io_guard.js source hash returned 12–3–1 for native; timed search varies with CPU scheduling and these runs are not independent held-out evidence. Only the final run is included in the release evidence. No claim of superiority or statistically calibrated global Elo is made.

## Verification

- 10 new Node test groups passed: controls, opening reservations, statistical tails, color-swapped replay, checkpoint resume, interruption/lock, corruption rejection, promotion conditions, all 11 real decision profiles, fixed-depth incompletion and CLI errors.
- Fresh isolated coverage of tournament27.js: 100% lines, 96.48% branches, 97.67% functions.
- 34 focused engine, repair and adversarial regression tests passed.
- Independent Python rules oracle replayed all final pilot records, including routes, legality and terminal outcomes.
- Chromium animation regression passed with zero page errors.
- HTML rebuilt using npm run build.

Evidence: evidence/tournament27/ (manifest, complete game pair records, partial and final summaries, TAP and replay results). Run commands in README. Existing mutation history retained; whole historical test/mutation campaign and fresh project-wide coverage were not rerun.

## Limitations and promotion policy

Equal nominal wall budgets are not equal CPU work; timed outcomes are nondeterministic. Deadline is soft and depth/simulation caps can bind. Capped games do not count as draws and disqualify promotion. Pairwise score/Elo estimates are descriptive, with undefined or infinite boundaries explicitly labeled. Paired sign-test inference assumes independent openings and a prespecified fixed comparison; no optional stopping or repeated promotion attempts without multiplicity control. The gate requires a two-engine timed schedule, all pairs complete, zero caps/overruns, at least 12 non-tied pairs, score >=55%, and p<=.05; held-out replication remains necessary. The pilot has only four pairs per matchup. Native remains the recommended default. No historical-version adapter or neural training has been implemented in this milestone. Hard kill may require manual stale lock and temporary-directory cleanup after verifying the process has stopped. Replay verifies consistency but not authenticity of performance metrics. This is a local CLI laboratory, not a new browser tournament interface.

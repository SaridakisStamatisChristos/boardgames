# Knight Moves Ultra v3.0.17 — Repair and assurance report

## Scope and verdict

Baseline: exact v3.0.16 source archive. This bounded successor campaign repaired browser worker protocol and cache lifecycle, accidental output destruction, and strengthened verification. Final isolated `verify_release.sh evidence/campaign17/final-release` exited 0. No production source changed after that run. Core game rules, search modules, native binaries, neural models, opening book and solvers have matching SHA-256 against the baseline. The UI and standalone HTML changed. No strength improvement or universal correctness is claimed.

Trillion Developer++ (ACO, adversarial review, assurance and evidence audit), Instant Reasoning Amplifier MAX+, and OmO Controller's chat-native fallback were used as in-session workflows. The real OmO RPC runtime was unavailable; no external multi-agent workers or additional model compute were claimed. Tool runs and evidence are local and reproducible.

## Reproduced defects and fixes

| Defect | Repair and regression |
|---|---|
| Sparse move variation accepted by browser | Reject holes/undefined entries before normalization. Baseline failure is retained in browser-baseline-failure.log. |
| Wrong optional boolean telemetry types accepted | Enforce boolean or absent for book, selective and cacheReused. |
| A cached-worker handler setter can throw during valid completion | Discard failed cache safely; still commit the validated move. |
| Interrupted direct output truncates prior HTML | Stage file next to destination, write+flush, rename and clean up. Actual RLIMIT_FSIZE=2048 test reproduced a truncation from 501,927 bytes to 2,048 in the pre-atomic builder; final code preserved prior complete HTML and Python output. |
| Build output may alias input through hardlink | Check distinct file identity against embedded source inputs before replacement. |
| Incomplete direct single-file research and model outputs | CLI, research and model/header writers now use same-directory staged replacement. Injected rename failures preserve old data. |
| Unstable raw CDP range identities falsely imply missed source | Retain historical metric; separately compute normalized observed spans from all run boundaries, union nested coverage. Synthetic negative fixture confirms missed ranges remain missed. |

Compatibility decisions: output symlinks/nonregular files are rejected instead of followed; an atomic replacement creates a new file identity, so unrelated hardlink aliases are not modified. Existing permissions are retained subject to the process umask in Node. No cross-file transaction or directory-fsync/power-loss guarantee is implied. Native compiler outputs and some new-run experiment records remain outside this single-file protection scope. Existing champion promotion already stages its replacement. New mutation runners refuse to overwrite existing results; fresh evidence directories are required for reruns.

## Final release gate (fresh exact production snapshot)

- Node 179/179 passed, line 100%, branch 97.80%, function 99.23%; each of 17 measured Node modules >=95% branches (minimum 96.15%).
- Native C++ 100% measured lines and functions, 96.30% branches, 98.56% regions. ASan+UBSan harnesses passed including the new native budget/cache/clock assertion harness; 302 CLI sanitizer records (300 valid, 2 invalid) yielded expected results.
- 15 Chromium browser scripts passed. All nine opponents in both geometries (18 configurations), native repetition search, opening book, restart, pondering/cache, no external requests or JS errors in the opponent matrix. 17 coverage captures. Historical raw range identities: 379/409 (92.6650%). Normalized observed non-whitespace spans: 529/529 (100%). All 43 nonblank/non-comment measured UI physical lines and all source UTF-16 units covered. Thirty raw zero-count identities are fully covered by the union. Normalized source-span coverage is not browser branch coverage and is not directly comparable with the previous raw range goal. Both metrics are preserved. No new Firefox or WebKit verification. Direct file navigation was blocked by the environment.
- Python statement coverage 351/354 (99.15%), branch coverage 153/160 (95.625%), including atomic_write.py. 11 gate tests, 5 record tests, 2 resource tests, and process-level training/league smoke passed. Added a positive statistical acceptance fixture built from actual legal game trajectories with synthetic model metadata; it is for statistics only, not provenance or strength evidence.
- Both full-depth benchmark programs exercised through the Node suite. The final gate retains separate Python statement/branch checks, per-module JS branch gates, native branch/line gates, normalized browser range/line gates.
- Earlier combined run stalled in a real-worker retry under competing workloads; the failure is retained in release.log and release.exit. The isolated browser retry passed and the final full gate exited zero. No timeout or failed harness was counted as a pass.

## Expanded mutation campaign

| Lane | Distinct new sampled mutants | Detected initially | Detected after matched replay | Surviving |
|---|---:|---:|---:|---:|
| JavaScript | 68 | 45 | 67 | 1 |
| C++ | 12 | 4 | 12 | 0 |
| Python | 14 | 12 | 13 | 1 |
| Browser | 8 | 3 | 7 | 1 |
| Total | 102 | 64 | 99 | 3 |

Detection rate across these distinct sampled mutants is 99/102, 97.06%, combining initial and matched replay outcomes, not a simultaneous fresh full-population score. Initial scopes and exact source hashes/spans are preserved. The stronger tests check actual recursive deadline polling, ordering keys, invalid model/proof/tournament controls, parallel terminal frontiers, CLI behavior, deterministic corpus/weight schedules, native budgets/TT matching/cache profiles and browser fault handling. Three final surviving mutants were NOT counted as killed:

1. league.js offset 2315: forcing the complementary sign-test branch when positive=0 yields zero complementary tail (including n=0), so p remains 1 in the valid domain.
2. gatecheck.py offset 5753: when n>0 and positive=0, summing the complete exact binomial tail yields 1, equivalent result with extra work.
3. ui.js offset 3089: replacing the OR between review and terminal checks with AND can call requestSearch unnecessarily, but its own early guard rejects either condition before starting a worker. Scoped observational redundancy, not global equivalence under arbitrary monkeypatching.

Original two historical survivors from the 136-case earlier campaign remain separate. The new JS generator enumerates 3,399 opportunities at this revision; only a sample was executed, not every generated mutation. Full native/Python/UI populations were not exhaustively enumerated. The source-pinned raw evidence and strengthened harnesses are supplied.

## Independent and formal verification

Fresh seeded independent Python rules/minimax oracle: 2,984 positions, 312 search comparisons on 104 sampled positions (Classic/Forge/Native), zero discrepancies. Certificate verifier: 40 graphs. Independent tablebase fixed-point audit: 1,108 certified states, 10,527 child transitions, zero rank/policy mismatches. Z3 4.13.3.0 returned UNSAT for counterexample formulas for six named native transition/encoding obligations. These are formal proofs of the stated mathematical expressions under legal-move preconditions, not a machine-checked proof of every C++ control path or full-game solution.

## Resource and stress verification

OS file-size limit tests protected existing HTML and model outputs with no residual staging directories after handled failures. 100,000 consecutive WASM searches under Node `--max-old-space-size=64` with 16-node caps, alternating five native modes, legal-move and unchanged-input assertions. All passed. 1,599,229 searched nodes, 1,395 resets, peak sampled RSS 54,145,024 bytes (51.64 MiB); post-GC sampled JS heap used 4,974,368 bytes first and 5,049,024 last. V8 reported total heap limit 117,440,512 bytes; the 64 MiB setting limits old space, not total process memory. No indefinite leak-freedom claim; multi-day soak and actual disk/memory exhaustion beyond the tested file-size limit are open.

## Reproduction

`sh verify_release.sh evidence/new-verification` — full gate (Linux development dependencies: Node22+, Python coverage/NumPy/Playwright, Chromium, GCC/Clang, LLVM tools).

`KM_MUTATION_OUT=evidence/new-js-sample node --expose-internals campaign17_mutation.js 4 2 OFFSET` — new deterministic sample offset; use `all` for the whole generated population (long run). `KM_MULTILANG_OUT=evidence/new-ml-sample python campaign17_multilang.py`; `KM_REPLAY_OUT=evidence/new-replay python campaign17_replay.py` (replays the archived initial sample). `python campaign17_formal.py`; `node --expose-gc --max-old-space-size=64 campaign17_stress.js` (writes fixed stress evidence path; copy prior evidence before rerunning).

See `evidence/campaign17/final-release`, `mutation-final-ledger.json`, `source-sha256.json`, and `independent-campaign17`. Exact source and HTML package hashes are independently checked at packaging.

## Residual work and boundaries

The full generated mutation population, exhaustive browser branch verification, portability on Windows/macOS/Firefox/WebKit and real local-file persistence, multi-day soak, full implementation proof and mathematically solved opening, and large isolated competitive tournaments remain unestablished. No new timed strength experiment was conducted. The raw CDP identity score still falls below the old 95% target; the normalized metric resolves the demonstrated accounting issue, not missing branch information. Existing v3.0.16 remains a rollback baseline. No blanket claim of defect-free software or SOTA.

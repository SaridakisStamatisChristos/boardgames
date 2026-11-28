# KnightMoves Ultra v3.0.25 — evidence-gated search optimization

## Scope and promotion
The v3.0.24 archive is preserved unchanged. This milestone changes only native exact-profile move ordering and root search. The identical C++ translation unit builds native and WASM backends. Legal moves, evaluation, neural models, opening books, TT identity, history semantics, JavaScript reference and MCTS, and universal movement interface remain intact. The UI title and package version are updated. The LMR profile retains the previous search ordering and root window procedure; different ordering would affect which moves it reduces. Exact profiles may select a different equally optimal move. No additional selective pruning, singular extensions, dense continuation history, parallel-search milestone or playing-strength claim is included.

## Implemented and tested
- Root PVS: first move uses the full alpha-beta window; subsequent moves use a null window and are fully re-searched when they improve alpha without reaching beta. An aspiration failure retries with the full root window as before. No result from an interrupted iteration replaces the completed result.
- Two distinct cutoff moves per ply with recency-weighted ordering. The old primary killer becomes the secondary when a different move cuts off.
- Bounded signed history updates with gravity: `h += bonus - h*abs(bonus)/4096`; the bonus is at most 1024, the initial value is zero and absolute history remains at most 4096. Earlier searched moves that fail to cause a cutoff receive half the negative reward. This prevents unbounded growth and distinguishes successes from failures. Integer arithmetic stays within range.
- Countermove: most recent cutoff response indexed by side and full encoded preceding move. The previous move is only an ordering hint, never a cache identity or legality rule. All candidates still come from legal generation; immediate goal and TT ordering dominate ordinary bonuses. The tables are reset for each search.
- Compile-time experimental flags allow independent reproduction: 1=root PVS, 2=two killers, 4=history gravity, 8=countermove. Default 15 is the selected combination. All executable and data sections of the selected candidate WASM match the final rebuilt WASM byte-for-byte; the only difference is the custom name section carrying the output filename (verified by section hashes).

## Benchmark protocol
Pinned v3.0.24 WASM, same depth-five request, score/depth equality and legal PV checks. Cold TT for each sample; one warmup, then three measured samples for development (seed 251) and five for holdout (seed 982451). Median per case; rotating variant execution order. Each set has 18 reachable positions from six seeded trajectories, each searched in modes 0,1,4, yielding 54 workload cases; not 54 independent game samples. Both geometries, both turns, history on/off. Fresh seed chosen for held-out validation after selecting variant 15 on development. No engine tournament or statistical strength conclusion. Timings are local WASM kernel wall time, including the actual search call but excluding input marshalling. Node counts are deterministic; wall times are environment-sensitive. Initial development and holdout files contain case medians, scores, nodes and states, not every timing sample; the reproduction script additionally records individual samples. Candidate labels in the original logs contain temporary paths; the source flags and reproduction script reconstruct them without those paths.

### Development candidate results
| Flags | Components | Total nodes | Geometric speedup vs baseline |
|---|---|---:|---:|
| baseline | v3.0.24 | 1,028,814 | 1.000x |
| 1 | root PVS | 951,580 | 1.073x |
| 2 | two killers | 977,800 | 1.036x |
| 4 | history gravity | 970,250 | 1.050x |
| 8 | countermove | 1,023,081 | 1.004x |
| 6 | two killers + gravity | 948,953 | 1.070x |
| 14 | two killers + gravity + countermove | 945,282 | 1.056x |
| 15 | all four | 876,800 | 1.120x |

All 378 candidate-vs-baseline development case comparisons matched scores and completed depths. Variant 15 reduced total nodes 14.78%; 51/54 cases used fewer nodes. Countermove alone gave negligible timing improvement; the combination was selected as a whole, not a claim that every component adds independent benefit. Not every workload benefits.

### Held-out results
| Metric | Baseline | Selected |
|---|---:|---:|
| Total nodes (54 cases) | 1,031,971 | 900,836 |
| Sum of per-case median times | 403.956 ms | 368.606 ms |
| Geometric mean paired speedup | 1.000x | 1.089x |

12.71% fewer aggregate nodes; 47/54 cases improved and 7 regressed in node count. Per profile node reductions: mode 0 14.07%, mode 1 11.45%, mode 4 12.59%. All 54 matched completed score/depth and legal PV. A separate seed 719023 with the tactical extension profile (mode 2, 18 depth-five cases, three measurements) matched all scores/depths and legal PVs; 262,007 → 232,027 nodes (11.44% reduction), 1.050x geometric speedup, 17 improvements and one regression.

Memory: WASM initial linear memory 19,333,120 → 19,398,656 bytes (+64 KiB); WASM binary 64,878 → 66,603 bytes. The baseline v3.0.24 TT and repetition benefits remain intact, as demonstrated by prior regression and warm search tests.

## Executed verification
- 144 independent unpruned minimax oracle checks (JS legal transitions, independent repetition tracking, pinned v3.0.24 leaf evaluation, actual completed depth). Both geometries, modes 0/1/2/4, history enabled/disabled and true draw. Score and chosen best-move set match. This checks finite depth two positions, not a full-game proof.
- 12 selective LMR depth-five trace comparisons matched score, completed depth, move and nodes. 48 budget interruption and recovery checks (budgets 1,2,17,257), legal fallback/PV, then score against baseline after interruption.
- 157 prior native history regression comparisons against v3.0.23; 42 deterministic MCTS comparisons; 53 core Node tests; 7 targeted Ultra tests; all three deep-contract lanes passed.
- Native history and adversarial harnesses passed with ASan and UBSan. Combined fresh native coverage, before comment-only source changes: 100% lines (90/90), 95.09% branches (542/570), 98.54% regions (743/754), 100% functions (61/61). Existing 95% release thresholds were not reduced. `verify_release.sh` includes the new oracle test.
- Real Chromium animation suite and 18 human-to-AI handoffs across all nine engines and both geometries, keyboard and mobile touch emulation passed. No UI movement code was modified.

## Limitations
This is a fixed-depth search-efficiency improvement, not evidence of increased Elo or universal speedup. Results are small, correlated workloads and local measurements; mode 2 uses a separate seed. We have not run full historical mutation/coverage campaigns, all legacy browser suites, full npm test, complete release verification, real-device tests, or cross-platform verification in this milestone. No new pruning was promoted; singular extensions and continuation-history experiments remain open because their exactness/strength and memory trade-offs require separate evidence. No neural training, mathematical solution or parallel backend work was performed. The next roadmap milestone remains parallel CPU/WASM search.

## Reproduction
From project root, with Node 22+, C++23 compiler, clang/wasm-ld, Python Playwright/Chromium as needed:
```
sh native/build.sh && npm run build
npm run test:search
npm run test:history
npm run benchmark:search -- 982451 5
sh reproduce_search25.sh
node --test test_engine.js test_compat.js test_forge.js test_adversarial.js
node --test --test-name-pattern='Native depth-three|All returned|Native rejects|Graph and neural|Persistent TT|Policy normalized|Native parallel exact' test_ultra.js
node test_campaign19_deep_contracts.js
python test_v3023_animation.py && python test_v3022_handoff.py
```
Evidence: `evidence/search25/` (baseline source/WASM, ablation/holdout/tactical logs, engine diff, tests, coverage, toolchain). The complete release gate can be run with `sh verify_release.sh` but is not claimed passed here.

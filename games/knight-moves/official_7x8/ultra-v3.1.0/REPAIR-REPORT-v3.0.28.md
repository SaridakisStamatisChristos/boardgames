# KnightMoves Ultra v3.0.28 — Neural self-play laboratory

## Disposition

Implemented the next roadmap milestone. **Neither candidate is promoted.** The default native engine, original deployed policy/value model, native and WASM binaries, and movement logic are unchanged. The new lab is a mixed native/MCTS teacher generation, CPU training, paired evaluation, and evidence retention pipeline, not a claim that neural play exceeds classical search.

## Implementation

- `selfplay28.js`: immutable configuration and source/model digests; symmetry-distinct four-ply opening reservation; frozen game-level train/validation/test assignment; deterministic native-depth or fixed-simulation MCTS decisions; optional exploration only during training; repetition-aware games; atomic per-game shards, resume and lock. The initial four random plies and randomly explored moves have no teacher labels. Capped games are excluded from training.
- `train28.py`: independent Python rules replay of all games before learning, duplicate canonical game/opening rejection, per-shard SHA-256 integrity, batches of at most 256 examples, current 48-wide policy/value architecture (16,483 parameters), warm start, reflection augmentation on training only, teacher-score/outcome blend, Adam, validation checkpoint selection, untouched test evaluation after selection. Factored policy targets use MCTS visit distributions where available; otherwise selected teacher moves.
- `evaluate28.js`: wraps the v3.0.27 paired tournament machinery with model and training provenance, frozen opening plans, atomic pair checkpoints, timed model-versus-teacher and model-versus-native matches, capped-game separation, overrun detection and statistical screening. No deployment writes or automatic promotion.
- `audit_selfplay28.py`: independent replay and cross-campaign canonical opening checks for the packaged experiments.

## Executed generation

| Campaign | Games | Goal wins | Repetition draws | Moves | Supervised rows (before augmentation, all splits) | MCTS visit rows |
|---|---:|---:|---:|---:|---:|---:|
| Pilot (depth 2, MCTS 12 simulations) | 100 | 95 | 5 | 3,910 | 3,374 | 342 |
| Scale (depth 3, MCTS 32 simulations) | 1,000 | 983 | 17 | 37,175 | 31,514 | 3,221 |
| Total | 1,100 | 1,078 | 22 | 41,085 | 34,888 | 3,563 |

Both experiments interleave 10% MCTS teacher games into native teacher data. Frozen splits are 80/10/10 and 800/100/100. Both geometries and first players are balanced across each of these splits. The validation and test games in these particular configurations use native teachers. The pilot was generated in two invocations (20 then 80 games), exercising actual resume. The larger campaign used a fresh opening plan selected solely for non-overlap with the pilot and previous evaluation openings. No capped training games occurred.

## Learning results

Both candidates independently warm-started from the existing deployed model. Twelve epochs were specified for each; epoch 2 (pilot) and epoch 12 (scale) were selected by validation objective only. The scale experiment completed 2,328 Adam updates. NumPy 2.3.5, CPU only, one BLAS thread (`OPENBLAS_NUM_THREADS=1`).

| Held-out metric | Pilot baseline | Pilot candidate | Scale baseline | Scale candidate |
|---|---:|---:|---:|---:|
| Supervised test rows | 349 | 349 | 3,389 | 3,389 |
| Value MSE | 0.572721 | 0.521758 | 0.898929 | 0.826031 |
| Policy cross-entropy (sum of three factored heads) | 4.575250 | 4.549768 | 5.548410 | 4.842384 |
| Decisive value sign accuracy | 80.37% | 81.62% | 63.76% | 66.50% |
| From-square head accuracy | 43.84% | 42.69% | 31.51% | 37.98% |
| To-square head accuracy | 27.51% | 25.21% | 16.26% | 23.22% |
| Move-kind head accuracy | 85.67% | 85.10% | 82.09% | 84.69% |

Scale test MSE decreased 8.11%; policy cross-entropy decreased 12.73%. These are supervised predictive metrics, not playing-strength measurements. The two test distributions differ and their absolute values are not a head-to-head comparison.

## Actual playing-strength screening

All matches use 12 ms nominal wall-clock budgets per decision, with color-swapped opening pairs. No flagged overruns. Capped games are not draws, are excluded from descriptive score, and disqualify promotion. Reported Elo is not a calibrated global rating.

| Candidate / opponent | Games | W | L | D | Capped | Resolved score | Paired sign p (one-sided) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pilot / existing MCTS | 8 | 2 | 6 | 0 | 0 | 25.00% | 0.9375 |
| Pilot / native | 8 | 0 | 8 | 0 | 0 | 0.00% | 1.0 |
| Scale / existing MCTS | 32 | 15 | 12 | 1 | 4 | 55.36% | 0.746094 |
| Scale / native | 32 | 3 | 29 | 0 | 0 | 9.375% | 1.0 |

The larger model shows a modest descriptive advantage against the incumbent neural model among resolved games, but not a statistically established improvement. Four capped games and the failed sign test block promotion; the candidate lost heavily to native. Both models remain research artifacts. The smaller model also fails the gate. The evidence supports retaining the incumbent model and native default, not a claim of neural superiority.

## Verification

- 1,100 generated games and 80 tournament games independently replayed with the separate Python rules implementation; 44,328 moves in total, 1,140 unique canonical four-ply openings across the generated games and evaluation pairs. This is opening-level separation, not a claim that no intermediate board repeats or that timed search decisions are independently reproduced.
- 11/11 new Node tests: actual deterministic sample replays, partial generation/resumption, invalid config, malformed/tampered shards, interruption, capped games, training/model provenance, fresh evaluation, pair checkpoint/resumption and locks.
- New JS modules: 100% line coverage, 96.92% branch coverage, 92.59% function coverage. Python coverage not measured.
- 5/5 Python trainer tests: feature orientation and augmentation, label normalization, bounded batches, tamper rejection, invalid model/budget, archived test metric reproduction.
- 31/31 existing focused engine/tournament tests. Chromium movement/animation test passed, including rapid input, multi-pass route, animation interruption and AI handoff. No new browser UI controls were added.
- Verified planning capacity for 10,000 unique openings; did not generate 10,000 games.
- Original 2,249 files retained; only existing package version, README, template version and generated HTML changed. New source, candidate models, data, tests and reports are additive. No fresh full historical mutation campaign or project-wide coverage run.

## Reproduction

See README section v3.0.28. `evidence/selfplay28/` contains all actual shards, manifests, model candidates, training reports, checkpoints, tournament game records and test logs. `npm run test:selfplay` and `npm run selfplay:audit` run the targeted regression and independent packaged-experiment replay. The lab is offline except for acquiring Python/NumPy if not installed. An example 10,000-game configuration is included.

## Limitations and next work

- The new generator is sequential, with up to 20,000 planned games per campaign subject to successful opening reservation. Actual generation was 1,100 games across two campaigns; 100k/1M campaigns and GPU training have not been executed. Training restarts from the frozen teacher; optimizer-state resume is not implemented.
- The tested mixed teacher setting `mctsEvery=10` selects one game per ten. The current alternating selector chooses half MCTS when `mctsEvery=1`, rather than all; pure-MCTS generation remains available via the older `league.js generate` pipeline, not the new shard runner. This edge case is documented rather than silently presented as working pure self-play.
- New independent campaigns must explicitly check reservations against earlier new campaigns; automatic exclusions cover historical policy datasets and, for evaluation, the current training campaign. The packaged experiments were cross-audited. No global cross-campaign registry yet.
- The current policy uses three factored heads, not a directly optimized joint legal-action loss. Longer search-budget trials, stronger MCTS training, hard tactical-position sampling, and independent replicated tests remain research work.
- The next roadmap milestone is v3.0.29, endgame tablebase generation. Full-game solving requires separate research into reachability, repetition and state-space size.

# UI mutation verification — round 4

## Verified predecessor and integration

PR #14 was merged into main at `9068e5e2bb6e856efedcd67a0b2a86d594dad2cc` after all 13 jobs in [run 46144757548](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46144757548) passed. The full fixed 844-candidate UI inventory had 748 assertion detections, 95 survivors and one runtime error. All 642 previously detected IDs were retained. The new comparison baseline records all 844 outcomes from the eight shard logs and rejects loss of any of the 748 detections on the same source and inventory.

## Independent edge contracts

Added a fresh-page DOM suite with 25 passing scenarios. It exercises null messages, illegal worker destinations, duplicate completion during injected reentrant validation, animation action blocking and settings/resize completion, Academy wraparound and defensive replies, direct defensive handler calls, four-ply AI undo, focus restoration, Studio imported positions and proof/PV guards, late worker messages, tournament exact node/time bounds, forged colors, oversized terminal games, malformed progress and tactical percentage formatting. Direct calls and reentrant adapters are explicit fault injection, not assertions that normal structured-clone messages can execute callbacks.

The advanced search API is frozen: an attempted injected search-failure fixture did not actually replace the function and was discarded, not credited as a detection. The independent edge suite does not change the production bundle, controller sources or candidate generator.

Local replay of the exact 96 previously open IDs:
- first 13-case suite: 38 detected, 58 survivors;
- expanded 25-case suite: 66 detected, 30 survivors;
- final 25-case suite including uncaught-page-error capture: 66 detected, 30 survivors, zero runtime errors.

By module: game 42/48; Studio 17/28; tournament 7/20. The prior runtime-error case app-312 now fails the explicit null-message recovery assertion. The final replay is bound to the tested edge-suite hash and records only assertion-based detections. See evidence/ui-round4-open-replay.json. The 25 edge cases are added to the existing 57 protocol cases; execution of the integrated 82-case suite and the entire 844-ID inventory is a new CI obligation, not established by this isolated replay. The runner snapshot now includes the new test file.

## Remaining equivalence candidates (not exclusions)

Several surviving mutations have strong source-specific equivalence arguments under ordinary valid controller state and unchanged engine contracts:
- app-54: for a column insertion, the destination is one of 0..4 or 20..24, never 5, so <5 and <=5 classify the same destinations.
- app-70: the initial animating flag is overwritten by the synchronous reset/cancelSearch before the first gameplay render; initialization of the Academy only renders its own controls.
- app-78: a valid Academy horizon begins odd and decreases by two per completed attacker/defender pair; a defender reply is reached only if the even remaining horizon after the attack is positive. Its decrement cannot yield zero.
- studio-ui-10: the outer tournament navigation wrapper explicitly sets gameView.hidden=false after calling the inner openGame callback.
- studio-ui-95: a winning position necessarily has no legal moves under the array engine; the changed expression preserves acceptance of a complete-depth PV and short terminal PV.
- studio-ui-181 and studio-ui-253: the winning-state check and the absence-of-legal-actions check coincide for supported board positions; Quixo.legalMoves rejects terminal positions, and a nonterminal position necessarily has a legal perimeter move.
- tournament-ui-71: an integer progress meter increment cannot equal a noninteger completed value; the independent progress ordering check rejects it.
- tournament-ui-76: for positive integer completed values, adding or subtracting one produces the same parity.
- tournament-ui-154: null moves fail property access inside the guarded try/catch, and the array engine rejects applying a move after a winning board.

These are candidate analytical arguments, not machine-certified equivalence proofs or score exemptions. Other survivors still require investigation; no closure claim is made. Raw detection counts remain unchanged by this classification.

## Next gate

CI is configured to run all prior checks, the integrated protocol suite, curated and strict sampled mutation tests, and all eight AST shards when labeled. A valid final inventory must retain every one of the 748 prior detections. 814/844 (96.45%) is only the conditional score if all 66 newly detected cases reproduce and no prior detection is lost. No merge is performed for this successor branch without verification.

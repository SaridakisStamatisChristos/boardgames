# Knight Moves Ultra v3.0.1 — repair pass

Baseline: the distributed KnightMoves-Ultra-v3.0.zip. Original source and release are preserved separately. Scope: correctness, input validation, evidence integrity, browser lifecycle; no new opponent or rule changes. Original 55 automated suites passed before changes.

## Findings and repairs

| Finding | Severity | Repair |
|---|---|---|
| Repeated calls to raw native search with a full history and different absent roots appended into the shared history array; reproduced global-buffer-overflow under ASan | High | Treat missing root as a separate per-search occurrence; never append to caller history. Dedicated native sanitizer reproducer and raw WASM test. |
| Promotion gate accepted 24 same-color results as 12 paired victories | High (research integrity) | Require complete opposing-color pairs, unique matching seeds, matching geometry, valid outcomes and reasons, and reconcile aggregate counts. Invalid evidence is rejected, not promoted. This validates structure, not authenticity. |
| Research games adjudicated threefold repetition but search never received history | High (semantic mismatch) | Pass actual match history to every agent; recorded old tournaments remain historical, not revalidated under the new protocol. History disables position-only transposition score reuse. |
| MCTS root tactical shield rejected a repetition-draw defense if opponent otherwise had an immediate winning pass | Medium | Evaluate terminal status and repetition before filtering unsafe moves. |
| Sparse neural weight arrays and graph weights bypassed JS array validation; invalid native evaluation mode accepted | Medium | Validate dense arrays and evaluation mode before inference. MCTS now validates canonical history keys too. |
| Asynchronous import could overwrite a later new match or a newer import | Medium | Match revision and import ticket guard; discard stale completions. |
| Opponent/difficulty/book changes could leave an old worker's result active; enabling pondering did not schedule it immediately | Medium | Cancel obsolete search, refresh analysis, schedule according to active settings. |
| Unexpected no-move reply in a live position left UI stalled | Medium | Pause with a recoverable diagnostic and Resume control. |
| Immediate winning MCTS moves lacked explicit policy visit labels | Low | Return one visit with winning move and value. |
| Unknown research profile inherited from Object.prototype and invalid tournament count were not rejected | Low | Own-property check and bounded positive tournament count. |

## Execution evidence

- `npm test`: 61/61, including 55 original tests and six new adversarial suites. Original promotion test fixture was made structurally valid under the corrected contract; its original positive/negative expectations are unchanged.
- Original native ASan reproducer: global-buffer-overflow, exit 1. Repaired version with same harness: exit 0. `native/test_history.cpp` is included.
- ASan/UBSan batch: 300 valid records and two invalid records, all correct return codes; no sanitizer diagnostics.
- Original browser suite: nine opponents x two geometries, native repetition, book, restart, move/hint/undo, pondering, no network requests and no page errors.
- Additional browser suite: delayed imports, competing imports, changing engine/difficulty in flight, enabling pondering and simulated no-move response. All passed.
- Fresh depth-five benchmark: 16/16 matched JS, WASM and native scores and completed depths. See `evidence/repair-benchmark.json` for timings. This small host-specific test is not a new strength claim.
- Research smoke duel: two games completed, promotion correctly rejected insufficient evidence. Not a meaningful strength estimate.

## Reproduction

```sh
npm test
python test_ultra_browser.py
python test_repair_browser.py
clang++ -std=c++23 -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all native/test_history.cpp -o /tmp/km-history-test
/tmp/km-history-test
clang++ -std=c++23 -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all native/engine.cpp -o /tmp/km-sanitizer
/tmp/km-sanitizer < evidence/repair-sanitizer-input.txt
node benchmark_ultra.js
```

## Residual limitations

Chromium direct file navigation remains blocked by the test environment's administrator policy. Browser tests loaded the exact HTML content; file-opening/reload storage and other browser/platform combinations were not independently tested. Research timing and tournament results from v3.0 were not repeated at scale after the history change. All shipped model weights and rule geometries are unchanged; no neural retraining, full-game solving, exhaustive verification or new human Elo claim. This is a targeted repair, not a proof of defect-free code.

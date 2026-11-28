# Round 5 — lifecycle assertions and timeout recovery

Run [46149456531](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46149456531) completed 12 of 13 jobs successfully. All eight mutation shards completed and the reconciliation counted 812 detected, 31 survived and one timeout from 844 candidates. The prior-detection regression correctly failed because tournament-ui-89, previously detected, timed out. The gain list contains 65 new detections, with one lost detection; net improvement is 64. No timeout is credited as a detection.

## Reproduced failure and repair

The exact tournament-ui-89 mutant changes the cleanup assignment that re-enables Run and Tactics from false to true. A fast isolated real-Chromium probe reproduces the resulting disabled controls immediately after cancellation. The full combined suite previously spent its 30-second budget on this mutant; cascading failures are a plausible explanation, not an independently proven diagnosis of the CI timing. No timeout limit or prior-detection threshold is changed.

The new lifecycle probe module executes in its own explicitly owned browser context. A complete named probe inventory with an explicit behavioral assertion failure can short-circuit the AST mutant execution; passing probes still require the complete existing protocol suite. The original source, standalone bundle and mutation generator are unchanged. The new probe module is included in the frozen campaign input set. Early detection scope is recorded in the ledger. Runtime errors and timeouts cannot qualify through the short-circuit path.

Six baseline scenarios passed in local Chromium. The exact six selected mutants produced explicit assertions, with observed short-circuit execution times of 0.20–0.30 seconds:

| Candidate | Assertion |
| --- | --- |
| tournament-ui-89 | Cancellation must release tournament controls |
| app-343 | Busy AI scheduling must not create another worker |
| app-223 | Puzzle input must remain locked during defender animation |
| studio-ui-156 | A zero-node terminal proof must be accepted by the terminal-result validator |
| studio-ui-266 | Terminal exploration focus must fall back to status |
| app-224 | Failed engine and no legal moves must display different recovery statuses |

The final case uses a mutable test-only engine facade and injected no-move conditions, not a claim that the ordinary nonterminal Quixo board can lack legal actions. The terminal proof case intentionally invokes the disabled handler to probe defensive validation. Both preserve production code.

An initial negative classifier test exposed an exception-only record being eligible for early detection. The predicate now requires the exact named inventory, valid case statuses and an assertion from a named case. Five classifier tests passed, including incomplete, duplicated, reordered, extra, exception-only, runtime-error and timeout records. The archived 12-case protocol plus the six probes passed locally (18/18); the integrated current 88-case suite must still be verified remotely.

With all 812 previously detected cases retained, these six additional detections would give 818/844 (96.92%), 26 survivors and zero timeout outcomes. This remains a projection. The existing mandatory 748-detection gate is unchanged; the failed run is not promoted to a new accepted baseline. No equivalent-mutant exclusions, production changes, or merge.

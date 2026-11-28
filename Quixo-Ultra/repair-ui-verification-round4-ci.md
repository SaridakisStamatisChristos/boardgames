# Round 4 CI integration repair and supplemental edge contracts

Run [46148105104](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46148105104) passed the Linux/Windows core jobs and native browser matrix. Chromium protocol and eight AST inventory jobs failed before candidate execution. The traceback was Playwright's "Please use browser.new_context()" from opening a second page on the implicitly owned context created by browser.new_page(). Reconciliation did not run. No score from that run is valid.

Local real Chromium reproduced the exact exception. An explicitly owned independent context successfully opened and closed an isolated page while the original page and context remained live. The integrated protocol suite now uses such a context for supplemental contracts, with automatic cleanup on success or exception. Existing test scenarios and the source-bound 748-detection regression gate remain unchanged.

## Additional targeted verification

Reconstructed the current game from the v1.0.5 archive plus the two previously merged tournament validation changes; controller, standalone bundle and generator SHA-256 hashes match the frozen CI baseline. Enumerated exactly 844 candidates. Six new scenarios passed in a real Chromium page using the supplemental suite's helpers, and each of the following seven previously open mutations produced a named assertion failure:

| Candidate | Observable contract |
| --- | --- |
| app-96 | No defender analysis after the puzzle horizon is exhausted |
| app-199 | Nested response cannot overwrite a completed hint |
| app-203 | Failed puzzle cannot initiate hint analysis |
| studio-ui-22 | Playing a ranked move enters exploration mode |
| studio-ui-251 | Nested response cannot overwrite a completed rank |
| tournament-ui-71 | Cannot skip progress sequence using an otherwise valid second-game record |
| tournament-ui-207 | Time-mode result cannot report zero search attempts |

The nested-response tests deliberately simulate reentrancy with mutable rule adapters, not a claim that real worker messages synchronously reenter the browser. The new cases are appended to the supplemental suite; no production files or generator changed. Local checks exercise the six additions and the context lifecycle, not the entire combined remote test suite. CI must independently confirm the combined 82 scenarios, curated and strict sampled mutation gates and all 844 candidate outcomes. The earlier 57 local supplemental detections plus these seven disjoint IDs suggest 812/844 if all prior outcomes reproduce; this is a projection, not a confirmed score.

No survivor is excluded as equivalent. Main remains untouched.

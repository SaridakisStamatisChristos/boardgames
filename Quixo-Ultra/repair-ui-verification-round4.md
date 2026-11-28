# UI mutation verification — round 4

## Verified predecessor

PR #14 was already merged into main at `9068e5e2bb6e856efedcd67a0b2a86d594dad2cc`. All 13 jobs in [run 46144757548](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46144757548) passed. The full 844-candidate UI inventory had 748 detections, 95 survivors and one runtime error, with zero lost detections. The exact historical ledger is preserved under evidence/ui-inventory-round3-baseline.json. The production controller and HTML SHA-256 values were independently reproduced locally from the archived source plus the two previously merged tournament fixes and match the ledger.

## Supplemental contracts and replay

The new independent browser boundary suite passed all 19 scenarios against the exact merged game/controller bundle. It adds animation-time action guards, reduced-motion and focus handling, failed-AI recovery, exact hint coordinates, multi-turn undo, Academy refutation and progress/navigation boundaries, Studio import feedback and simultaneous winners, exact PV root validation, stale-worker validation/fallback ownership, and Tournament timing and overlong-game checks. A test-only mutable facade preserves every original Advanced API method but permits explicitly injected engine failures; the actual production API is frozen and unchanged. Other fault injection is scoped to an isolated DOM page. The initial two failed test assertions were traced to attempted writes to the frozen API, corrected using that facade, and the baseline then passed.

The first focused replay detected 40 of the 96 previously open candidates. The final replay of all 96 using the frozen supplemental suite detected 57, including app-312 (previous runtime error), and left 39 survivors, with zero runtime errors. One previously detected candidate was tested as an extra control in the initial replay and excluded from the count. The new local result is not a full combined campaign. If prior detections are retained, the full CI inventory should reach 805/844 (95.38%). The previous 57 protocol scenarios remain intact, with 19 additional boundary scenarios integrated; combined execution and strict mutation gates must be independently verified by CI.

## Equivalence review — no adjusted-score credit

Some surviving cases appear redundant under valid data and the unchanged independent engine, but are NOT removed from the raw score:
- app-54: for a legal column insertion, the destination is in 0..4 or 20..24, never 5, so changing the top-end threshold from <5 to <=5 cannot distinguish a valid hint.
- app-70: the initial animation flag is reset by cancelSearch before initial render.
- app-78: a normal odd puzzle horizon remains a positive odd number after a completed attacker/defender pair; a zero remaining count after that pair is unreachable for the intended puzzle flow.
- studio-ui-95: on a winning board, the unchanged independent rules engine returns no legal moves. The two terminal conditions overlap for legal PV replay.
- tournament-ui-76: for positive integer completion counts, (n-1)%2 and (n+1)%2 have identical parity.
- tournament-ui-99: incorrect opening count is independently excluded by the seeded-opening equality check.
- tournament-ui-154: null moves fail property access within the report validator's catch, and subsequent moves on a terminal board are rejected by the independent rules engine (as previously reviewed).

These are analytical candidates, not an exhaustive equivalence classification. Some other survivors remain genuine verification opportunities. For example, tournament-ui-71 warrants an out-of-order progress message with an otherwise valid second-game record. No unresolved case is credited as detected or equivalent.

## CI protection

The snapshot now freezes the supplemental test module in addition to the prior nine inputs. The source-bound historical regression gate advances from 642 to 748 mandatory prior detections. It rejects any inventory mismatch or lost detection. The full CI campaign remains diagnostic with respect to the remaining mutants; a green reconciliation means all prior detections are retained, not universal closure. No production controller, bundle, engine, or mutation generator changes are included.

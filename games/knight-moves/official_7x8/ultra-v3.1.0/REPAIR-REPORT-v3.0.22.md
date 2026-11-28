# Knight Moves Ultra v3.0.22 — movement and turn-handoff repair

## Reproduced defects

1. v3.0.21 treated an ordinary sphere destination click as a preview, not a committed move. The displayed sphere moved, but the live position and turn did not. The new browser regression fails against the exact v3.0.21 HTML at its first destination click (`evidence/movement22/baseline.txt`).
2. An imported or reviewed match could be paused while a human was allowed to move. A human commit did not clear `paused`, so the AI turn could remain unscheduled. A valid human move now resumes normal turn handoff; invalid clicks do not.

## Design and repairs

- Default: select the sphere, then click a highlighted reachable friendly destination once. The existing engine finds its shortest legal route, including indirect multi-pass routes, commits exactly one turn, clears selection, records history, saves and schedules the opponent. No extra confirmation.
- Optional **Plan route manually**: choose intermediate receivers explicitly and use Finish pass (or click the preview sphere). A winning or exhausted route still finishes automatically. Toggling this option clears the pending selection without committing. It is an in-session UI preference, not a saved match rule; default off on page load.
- Legal targets and execution both come from the same existing engine legal moves. No pass geometry, occupancy, terminal, no-revisit or draw rules are changed. All strategically distinct endpoints remain available in automatic mode; alternate paths remain available in manual mode.
- Reselecting an already-selected block/sphere cancels selection in default play. Hotseat status identifies Player 1 / Player 2. A valid human commit resumes AI after import, review or explicit pause; AI-only paused games still require Resume.
- Updated help, version metadata, UI labels and seven older preview-specific browser tests to opt in to manual routing. No historical assertions removed.
- Underlying JS rules/search modules, native C++/WASM, learned models, opening book, old archives and mutation/research evidence preserved.

## Executed evidence

| Gate | Result |
|---|---|
| v3.0.21 baseline replay of new test | Expected FAIL: first receiver click did not commit |
| New movement regression | PASS: 32 alternating direct passes; 355 seeded reachable-game moves (197 passes, 158 knight block moves; 137 of the passes indirect); independently computed full legal-move sets, highlighted targets, resulting state and history; manual routes, cancel, rotation, import, terminal goal, draw, undo, review, native handoff for both colors/geometry |
| New handoff regression | PASS: 18 real post-pass AI replies, all nine engines × both geometries; keyboard Enter/Space; mobile touch |
| Core Node tests | 53 passed, 0 failed; includes all 3,080 directed square pairs, pass geometry/intervening opposing blockers, multi-hop legality, legacy fixture and adversarial checks |
| Existing browser suites | 17/17 passed; logs and exit statuses in `evidence/movement22/browser/` |
| Build | PASS (Node.js 22); standalone HTML generated from source |

## Limitations

The full `npm test` command was attempted in a parallel run but interrupted by the execution time limit; its partial log is labeled `node-tests-interrupted.txt`, not a passing result. The focused 53-test core gate was rerun independently to completion. The historical mutation, training, performance and native recompilation campaigns were not rerun. Browser tests loaded the exact HTML into Chromium offline; the sandbox blocks direct `file://` navigation/reload. Mobile tests used Chromium touch emulation, not physical hardware. Random reachability tests are finite, not an exhaustive proof of all possible game states. Historical evidence remains historical.

## Reproduce

- `npm run build`
- `node --test test_engine.js test_compat.js test_forge.js test_adversarial.js`
- `python test_v3022_movement.py`
- `python test_v3022_handoff.py`
- `KM_HTML=/path/to/v3.0.21.html python test_v3022_movement.py` (expected failure against old default behavior)
- Browser tests require Python Playwright and Chromium (set `CHROMIUM_PATH` for the two new scripts if needed).

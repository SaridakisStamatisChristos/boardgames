# Round 5 — UI closure review

## Verified predecessor

[CI run 46173349591](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46173349591) passed all 13 jobs. All 844 AST cases ran: 814 detected, 30 survived, no runtime errors and no lost prior detections. Its exact outcomes are frozen in `evidence/ui-inventory-round4-baseline.json`. The current gate requires retaining every one of those 814 detections on the same inventory.

## New local verification

The standalone bundle and three controllers were reconstructed from their source and matched the predecessor's SHA-256 values exactly. TypeScript 5.8.3 regenerated the identical 844-case manifest. A fresh-context Chromium suite passed 17/17 scenarios. All 30 surviving IDs were replayed against it: 21 detected, nine survived, no runtime errors or infrastructure failures. Assertion messages and test/source hashes are recorded in `evidence/ui-round5-open-replay.json`.

New contracts cover initial editor mode, exact rank depth and PV constraints, keyboard focus recovery, malformed progress sequencing, report shape/seed replay prerequisites, and rejection before invoking the rules engine on a terminal position. The fail-fast checks explicitly constrain engine work on malformed reports, even where an eventual seeded-opening comparison would also reject the input. They are operational contracts, not merely acceptance tests.

Three cases use explicit dependency fault injection or a direct disabled-handler call: app-211 (contradictory proof adapter), app-224 (search allocation failure plus no legal moves reported by the rules adapter), studio-ui-156 (terminal verification callback). App-52 tests an injected Map allocation failure inside the actual advanced engine, not a fabricated replacement of its frozen API. These are defense-in-depth tests, not claims of ordinary reachability. Instrumentation is restored in finally blocks.

A useful falsification: initial arithmetic analysis of tournament-ui-191 and tournament-ui-211 only covered ordinary primitive opening IDs. A structured-cloneable object with non-callable valueOf and toString causes an exception under the mutants. Both are now detected, not classified equivalent. Other seemingly redundant opening checks were similarly distinguished by the fail-fast rules-call contracts.

## Remaining nine: source-specific equivalence arguments

All are still counted as survivors. These arguments concern user-visible, event-boundary game state and the normal supported engine/DOM contracts; arbitrary script injection, transient DOM mutation records or intentionally broken dependencies are outside that equivalence scope. No adjusted mutation score or automatic exemption is claimed.

| ID (UTF-16 span) | Original -> mutant | Argument and invariant |
| --- | --- | --- |
| app-54 (9215:9216) | < -> <= | A legal column insertion ends at index 0..4 or 20..24, never 5. The condition differs only at 5. |
| app-70 (455:460) | false -> true | Initial animating is overwritten by the synchronous reset -> cancelSearch before first gameplay render. The earlier populate call only renders Academy controls; neither it nor its callees reads animating. No asynchronous interleaving occurs before reset. |
| app-78 (12235:12237) | <= -> < | A validated puzzle horizon is a positive odd integer. A defense is reached only after an attack leaves a positive even horizon; the reply leaves a positive odd horizon, at least one. Neither comparison is true. |
| studio-ui-10 (10028:10033) | false -> true | The outer navigation wrapper synchronously writes gameView.hidden=false after calling the inner openGame callback; openTournament synchronously writes it true after that same callback. The final visible state is identical. This does not claim equality of intermediate DOM mutation records. |
| studio-ui-181 (3130:3132) | OR -> AND | Verify uses job OR winner OR no legal actions. For any valid board and side, a terminal line implies legalMoves is empty regardless of tie attribution. Conversely, if no legal actions exist on a nonterminal board, every perimeter cell must be opponent-owned; the top row would then be a winning line, contradiction. Thus winner and no legal actions have identical truth values. |
| studio-ui-209 (1455:1457) | OR -> AND | When edit=true, selected=null (initial state, load, clear, back or toggle all preserve/reset it; painting invokes load). Legal moves have integer source indices, so none matches selected. When terminal, legalMoves is empty. Hence the final no-matching-move term already disables every arrow in either state. Otherwise both edit and winner are false. |
| studio-ui-253 (3077:3079) | OR -> AND | Same winner/no-actions equivalence as studio-ui-181, for Analyze rather than Verify. |
| tournament-ui-76 (6910:6911) | - -> + | completed is an integer 1..200 at the color check; completed-1 and completed+1 are nonnegative and differ by two, hence their remainder mod 2 is identical. |
| tournament-ui-124 (6828:6830) | OR -> AND | The preceding checks enforce integer opening and positive completed no greater than 2*pairs. The surviving exact equality opening=ceil(completed/2) implies 1<=opening<=pairs. Noninteger objects are rejected before relational coercion by the unchanged type guard. Therefore weakening the two explicit range checks does not change final rejection. |

Source bindings: app.js SHA-256 6862410c2501fe8c4301b01e7780947d27bd9c59108063ea8297cdc9cdd9faa7; studio-ui.js 2144d8d5cf8f563c59762aebeff09b95851769788eb5ea8ed240a5e5bb1fbddd; tournament-ui.js 2b947cf548fbfed29f86ff65801b262cb78be53824fd89bcd7471e91bde83f86; candidate generator 8d197e5aeea4fc51daf99a7cdbec16041ddccbb00d2745835f11455d1c35ee4f. Rules engine 15db700f00dd9264a7c295c265287fb89771145177bffd9ed05979e6d55c04ee; Studio service 4b7c0d1cb20da6a141c4c6e5551b896dd8b1ee47594dfac4875d532dd5eebefa; puzzle catalog e8c570ccdb45246a02a5d898080be5ab48649dd066a8461638740330622b3ee4. These arguments require re-review if their dependencies change.

`node ui_equivalence_lemmas.js` passed locally: 44 insertion geometries, 131072 perimeter-mask/player checks, 84 horizon transitions, 121003 representative progress-boundary comparisons and 10100 parity checks. These are executable finite supporting lemmas, not machine proofs of all nine controller mutations. In particular, representative primitive progress values alone do not prove equivalence for arbitrary structured-cloneable objects (see the counterexample above).

## CI obligation

The integrated protocol suite now contains 99 scenarios (57 original, 25 independent edge and 17 final targeted). The runner snapshots the new suite file too, and uses an independently owned browser context. Production controller and generator hashes are unchanged. The full 844-case run must preserve all 814 prior detections and report every candidate. 835/844 (98.93%) is a conditional projection until integrated CI reproduces the isolated results. Nine analytical arguments remain review candidates, not exclusions. No merge is performed for this update.

# Round 6: residual mutation analysis

## Verified predecessor and scope

[CI run 46151212774](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46151212774) completed all 13 jobs. The exact 844-candidate inventory reconciled to 818 detections and 26 survivors, no runtime errors or timeouts, and zero lost prior detections. The new source-bound baseline preserves each of those 818 detections, not merely the aggregate.

Local reconstruction from the v1.0.5 archive plus the two earlier tournament validator repairs reproduced the controller, bundle and generator hashes exactly. The new residual suite passed five baseline scenarios in real Chromium, then replayed every one of the 26 prior survivors. It detected five, with 21 remaining, and no runtime errors. See evidence/ui-residual-round6-local.json. The five tests are integrated into the protocol suite in a separate explicitly owned browser context; the integrated suite and full current campaign remain pending CI. No production controller, standalone bundle, engine, or AST generator changed.

| Newly detected | Counterexample rejected by original controller |
| --- | --- |
| studio-ui-205 | Partial rank claims depth 2 when requested depth is 1 |
| studio-ui-287 | Fractional depth 2.5 with legal terminating PVs for every root |
| studio-ui-271 | Legal two-ply terminal PV declared as one ply |
| tournament-ui-204 | Valid-range opening ID 2 reported as first game of opening 1 |
| tournament-ui-175 | Both paired color assignments swapped, retaining unique colors and recomputing the summary |

## Analytical review of the remaining 21

These are conditional equivalence arguments, not machine-certified equivalence. Domain: ordinary public UI interactions and structured-clone worker data, the unchanged independent rules/tactics/tournament engines, no adversarial runtime monkey-patching, no observation of intermediate synchronous DOM writes unless explicitly stated, and behavioral acceptance/rejection rather than execution cost. A source change or domain expansion invalidates the relevant reasoning. No exclusions are applied to the raw score.

The expressions below describe actual textual substitution; JavaScript AND precedence is higher than OR.

| ID | Conditional argument |
| --- | --- |
| app-54 | A legal vertical insertion has a destination in indices 0..4 or 20..24, never 5. Thus <5 and <=5 classify the same legal destinations. |
| app-59 | In the normal puzzle flow, a nonzero win sets a stopped phase before returning control or starting an animation. Busy search jobs are cancelled on entering puzzle mode and no puzzle hint starts an asynchronous search. Remaining animation, phase and turn guards cover the omitted independent win/busy guards. Requires normal event-flow invariant. |
| app-70 | Initial animating is overwritten by cancelSearch during the first reset, before the first game render. Requires ordinary synchronous startup. |
| app-78 | Defender analysis is entered only after an attacker action that leaves a positive horizon. Academy horizons are positive odd integers. A completed attacker/defender pair leaves a positive odd number; zero is unreachable at this guard. |
| app-211 | The same horizon invariant excludes exhausted defender-pair state. A defender move that wins for the defender is disproven in exact fixed-attacker analysis, so the unchanged disproven guard covers it. An attacker win enters the preceding solved branch. Requires genuine tactical service and successful legal replay. |
| studio-ui-95 | For a valid board, zero legal moves implies terminal: absent a line, at least one perimeter cell is not an opponent cell (otherwise the opponent owns a full outer row), hence at least one insertion exists. A terminal board has zero legal moves by Q.legalMoves. Thus the two disjuncts are equivalent as predicates on legal replay. |
| studio-ui-181 | Studio Analyze disable predicate: on a valid board, terminal iff no legal moves by the argument above; changing OR to AND between those terms is redundant. |
| studio-ui-253 | Same terminal/no-moves invariant for Studio Verify. |
| studio-ui-209 | Edit mode always has selected=null (initial state, load, or toggle). No legal move has a null source. A terminal board has no legal moves. In both cases the independent legal-arrow predicate disables the arrow. |
| tournament-ui-76 | Accepted completed count n is an integer 1..200; (n-1)%2=(n+1)%2. |
| tournament-ui-124 | The lower/upper opening bounds are implied by required opening=ceil(completed/2), 1<=completed<=2*pairs. |
| tournament-ui-191 | Opening integer is implied by equality to ceil(completed/2); completed>total implies opening>pairs, because total=2*pairs. The latter guard remains. |
| tournament-ui-211 | Integer and lower opening bounds are implied by equality to ceil(completed/2) and positive sequential completed count. |
| tournament-ui-99 | Canonical seeded-opening equality at the end requires the exact opening array length. A non-array games value cannot pass the remaining length/record checks and T.summarize's iterable record validation for ordinary structured-clone data. This argument excludes custom iterators/toJSON functions, which are not transferable as worker data. |
| tournament-ui-142 | Canonical seeded-opening equality requires the exact history array and length; bad types either fail replay or fail final equality. |
| tournament-ui-148 | Null opening access throws within the catch; a wrong opening ID fails canonical seeded-opening equality. |
| tournament-ui-154 | Null/undefined move access throws in the catch; falsey primitive data fails turn validation. Any move after a winning replay is rejected independently by Q.apply, which refuses a terminal input board. |
| tournament-ui-158 | Final canonical seeded-opening equality binds board and turn; the same deterministic rules replay produces those values. |
| tournament-ui-165 | Canonical seeded-opening equality forces the correct opening array and length; incompatible types cannot encode the canonical array in the stated data domain. |
| tournament-ui-176 | Canonical seeded-opening equality binds both ID and history. Invalid types either throw during replay or fail final equality. |

### Deferred: studio-ui-10

The inner Studio-to-game handler flips gameView.hidden from false to true. Its outer Tournament wrapper subsequently sets gameView.hidden=false before returning for ordinary Game navigation (and sets it true for Tournament navigation). The final visibility is therefore unchanged, but transient attribute mutations and browser focus/observer behavior may be observable. Leave this candidate unresolved rather than claiming unconditional equivalence.

### Executable supporting checks

The local finite checks passed: 22 column insertion actions, 10,100 parity cases, 10,100 legal progress range cases, 131,072 opponent/blank perimeter-mask configurations with blank interior across both players, and 3 odd-horizon transitions. The perimeter sample is not an exhaustive 3^25 board enumeration; the full-domain implication above is an analytical argument. The tests are retained in ui_residual_invariants.js and wired into Chromium CI.

Relevant locally verified SHA-256 dependencies:
- engine.js: 15db700f00dd9264a7c295c265287fb89771145177bffd9ed05979e6d55c04ee
- tactical.js: a16eff111fbe6605e511ed9d015513f2baad6e7b78ff0bd5a90c929f85d35875
- studio.js: 4b7c0d1cb20da6a141c4c6e5551b896dd8b1ee47594dfac4875d532dd5eebefa
- tournament.js: 622225229df19093c35d6ef993e77e3b0da29dd12e1ea6aabdd09400782dd9d3
- Controller, standalone bundle and generator hashes: evidence/ui-inventory-round5-baseline.json.

If all 818 prior detections are retained and five local detections reproduce, the next full score is 823/844 (97.51%). This remains provisional. The 20 conditional arguments and one deferred case receive no adjusted-score credit. The latest accepted baseline remains the green run cited above.

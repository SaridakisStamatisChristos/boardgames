# Round 7 — complete catalog and navigation semantic audits

## Accepted baseline

[CI run 46166964060](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46166964060) passed all 13 jobs. All 844 UI AST candidates were reconciled: 823 detections, 21 survivors, no runtime errors or timeouts, and no lost prior detections. The exact 844-ID ledger reconstructed from the eight shard logs is retained in evidence/ui-inventory-round6-baseline.json. The mandatory regression gate advances to all 823 detections. No conditional equivalence credit is taken.

## Exhaustive reachable Academy catalog audit

`node ui_catalog_invariants.js` enumerates every legal attacker action from all 132 shipped puzzles and recursively explores every continuation permitted by the UI's deterministic first optimal defender policy. It memoizes board, turn and remaining horizon per puzzle. Terminal actions, exhausted horizons, unknown proofs and missing replies stop as in the actual controller. It checks the original guard and both exact AST substitutions (app-78, app-211) at every reached defender reply. The script passed locally:

| Horizon | Puzzles | Attack states | Legal attacker actions | Defender replies | Nonterminal disproofs | Defender wins |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 60 | 60 | 1,551 | 0 | 0 | 0 |
| 3 | 60 | 120 | 3,326 | 1,640 | 1,547 | 33 |
| 5 | 12 | 43 | 1,217 | 662 | 609 | 21 |
| Total | 132 | 223 | 6,094 | 2,302 | 2,156 | 54 |

Zero unknown results, zero missing replies, and zero differences between original and mutant predicates were observed. The exact total counters are asserted for reproducibility. This is exhaustive within the shipped catalog and genuine deterministic defense policy, not all possible Quixo positions, alternative service implementations or adversarial reentrancy. The earlier hypothesis about puzzle #7 was corrected after checking the exact AST edit: app-211 changes the second OR, not the first, so that nonterminal disproof does not distinguish it.

## Navigation observation audit

`python ui_navigation_audit.py --output evidence/ui-navigation-audit.json` constructs the exact studio-ui-10 mutant using the AST generator's UTF-16 offsets, compares 243 length-five navigation sequences across two focus regimes, and checks 2,430 matched stable snapshots. In local Chromium 144.0.7559.96, the original and mutant agreed on stable visibility, aria-pressed, active focus, live injected worker count, controls and Studio board child count. Both executions had zero state-invariant violations and page errors.

However, a MutationObserver distinguishes the intermediate hidden attribute changes on Studio-to-Tournament navigation: original old values ["", null], mutant ["", ""]. This rules out unrestricted DOM trace equivalence. Stable-state agreement is not a claim that the two implementations have identical intermediate effects. No mutation detection or equivalent-mutant exclusion is claimed for this candidate.

## Provenance and disposition

The locally tested source SHA-256 values match the accepted controller, bundle and generator baseline. Additional catalog dependencies:
- engine.js: 15db700f00dd9264a7c295c265287fb89771145177bffd9ed05979e6d55c04ee
- bitboard.js: 1f3ea5a9b13c8369e721e3d70d5bb3beb999e9853913fed0cb17a3a4d26477a9
- tactical.js: a16eff111fbe6605e511ed9d015513f2baad6e7b78ff0bd5a90c929f85d35875
- puzzles.js: e8c570ccdb45246a02a5d898080be5ab48649dd066a8461638740330622b3ee4

Standalone build and inherited 838-candidate core evidence checks passed locally. Both new audit scripts are mandatory Chromium CI steps with fresh report artifacts. The production files, protocol suite, mutation generator and mutation detector are unchanged. The new checks are separate audits, not artificial mutant kills. The 21 survivors remain in the denominator; 20 have conditional arguments and one has observed trace differences. The current raw score is 823/844 (97.51%), not 100%. The next run must confirm the new checks and retention of every previous detection. Recommend ending repetitive mutation passes after this scope is accepted rather than manufacturing a perfect score. Main remains untouched.

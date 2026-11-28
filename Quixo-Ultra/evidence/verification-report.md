# Quixo Ultra v1.0.2 — six-pass verification dossier

Scope: successor of v1.0.1, preserving all rules, puzzle data and search semantics. Actual execution used local shell/Node/Python/Chromium. Requested plugin guidance was applied as separate verification lenses (Trillion ACO/assurance/adversarial, OmO native fallback, Full IT Company QA/release, AGI Godmode completeness, AGI Glyph declarative gate semantics); no external OmO runtime or separate autonomous agent process was available. No GitHub writes.

## Pass 1 — automated mutation campaign

TypeScript AST enumerated 838 eligible single-edit candidates across eight production modules. Seed 20261128; 16 selected per file, stratified across operator families. Initial fast suite on v1.0.1: 63 killed, 65 survived. Targeted v1.0.1 follow-up: 98 killed, 28 survived, 2 timed out. Final v1.0.2 campaign: 104 killed, 24 survived, zero timeouts or invalid mutants. The raw detection rate is 81.25%. All 22 separate curated mutants were killed. These are sample-specific results, not an exhaustive score or proof. The final candidate campaign added an extra visual fallback test while running; earlier killing assertions were retained, so this is a staged campaign rather than an identical frozen test suite for all 128 rows. The packaged runner now snapshots JS inputs once and records their hashes and test names; it also distinguishes timeouts from test failures. See the JSON manifests and results.

A deterministic, separate survivor fingerprint probe exercised deeper search, capped search, ranking, tactical and tournament reports: 14/24 changed observed behavior, 10/24 had identical fingerprints. A difference may only reflect ordering, tie-breaking or work counts; it is not automatically a correctness failure and is not included in the 104 killed. The following nine survivors are analytically equivalent candidates under the existing domain contract, not formally certified or deducted from the raw score:

| Mutation | Rationale |
|---|---|
| engine-02 | `i < 5` vs `i <= 5` only changes i=5, already a perimeter cell by i%5===0. |
| bitboard-10 | Push delta cannot be zero for any distinct legal insertion endpoint. |
| bitboard-16 | On unsigned 25-bit masks, summing high-nibble counts into the adjacent byte rather than the current byte retains the byte-sum; high nibble of the final byte is empty and no nibble sum carries. Not claimed for arbitrary 32-bit masks. |
| advanced-13 | Exact threshold M−100 is unreachable: heuristic magnitude is at most 12×420 for nonterminal states, and mate distances are within eight plies. |
| tactical-01, tactical-16 | Recursive visit receives only nonterminal children; terminal states are evaluated before recursion. The terminal check is defensive. |
| tactical-15 | Nonterminal positions must have a legal outer cube, since an entirely opponent-owned outer ring would already contain an opponent line; zero-horizon positions exit earlier. |
| academy-01 | Adding the fourth full rotation duplicates the identity transform. |
| academy-14 | Rotating every representative one additional time permutes the same D4 orbit. |

bitboard-15 remained indistinguishable on the probe but is not classified equivalent. Other survivors retain open distinguishing tests, including cache/mate-distance and ranking/budget behavior. The full strict AST mutation gate intentionally remains unsatisfied.

## Pass 2 — coverage and test repair

Node 22.16.0 native V8 coverage measured eight named modules. All had 100% line and function coverage and >95% branch coverage on the final repeat run. Aggregate branch coverage 98.13%; individual results in `final-coverage.json`. Browser-target source entry points were executed with original filenames in VM contexts (no rewritten production logic); the visual adapter exercised animation, fallback, geometry and audio control, separately from Chromium real rendering. UI controllers app.js, studio-ui.js, tournament-ui.js are not included. No V8 ignore markers or excluded branches were added. The coverage parser initially failed on the actual Node output (newline consumed in regex); repaired and regression tested, then complete gate rerun passed. `final-release-parser-before.txt` preserves the failure.

## Pass 3 — cross-browser verification

Nine Chromium suites passed. Chromium 144.0.7559.96 real browser smoke also passed. Firefox and WebKit executables absent. Playwright installation attempted; DNS lookup for cdn.playwright.dev failed. `browser_matrix_test.py` supports all three engines; `browser_regression.py` supports all nine suites via QUIXO_BROWSER. Cross-browser certification remains open; no fabricated Firefox or WebKit pass.

## Pass 4 — native persistence

Real `localStorage` read/write, reload, new page in same context, and persistent-profile browser restart checks implemented for both same-file and loopback HTTP origins. Actual Chromium navigations blocked with net::ERR_BLOCKED_BY_ADMINISTRATOR for both origins. Browser-profile restart checks could not execute. Existing stub/denial regression tests passed, not equivalent to native persistence. Strict matrix gate fails on unavailable browsers, blocked storage or failed restart.

## Pass 5 — heap and resources

Chromium CDP HeapProfiler.collectGarbage, Runtime.getHeapUsage and Memory.getDOMCounters measured a warm baseline and five batches of 36 cancellation cycles (180 total after 24 warm-up). 215 object URLs allocated/revoked, no outstanding resources; used JS heap 1,276,284 to 1,317,320 bytes (+41,036, 3.2%); DOM nodes 1,582→1,582, documents 1→1, event listeners 79→79. Gate limit max(1 MiB, 20% baseline), no more than 100 extra DOM nodes or one extra document; passed twice. Existing independent 750 injected-cancellation regression and 10 completed real AI searches passed. This is post-GC renderer heap profiling over a bounded workload, not worker-isolate heap snapshots, total RSS measurement, or an unlimited soak.

## Pass 6 — regression, production repair, distribution

Reproduced tournament summary defect: invalid lane produced incidental TypeError; negative/nonfinite/fractional nodes, invalid elapsed/depth/overrun metrics were accepted, risking invalid exported statistics. `tournament.js` now validates each move's lane, safe integer node count, nonnegative finite elapsed/overrun, depth 0–8 and overrun ≤ elapsed. No game rules or AI search algorithms changed. Regression test failed against original, passed after repair; concrete before/after in `metric-reproduction.json`. Final 79/79 Node test groups, 9/9 Chromium suites, 22/22 curated mutants. Source bundle matches deterministic builder; eight malformed distribution cases rejected. Final core release gate exit 0. No claim of complete cross-browser/native-storage or zero-survivor mutation gate. Baseline v1.0.1 preserved.

## Declarative gate ledger (AGI Glyph)

Grounding: α₁ = sample-based automated mutation campaign detects all selected mutants; α₂ = each named coverage module exceeds 95% branch; α₃ = all three browser smoke tests pass; α₄ = native storage across reload and restart; α₅ = bounded renderer heap gate; α₆ = final available regression and packaging gate. These are propositions, not executable commands. Epistemic marks use the declared evidence model, not claims of mathematical necessity.

```text
α₁∷ℙ
α₂∷ℙ
α₃∷ℙ
α₄∷ℙ
α₅∷ℙ
α₆∷ℙ
✓(¬α₁)
✓α₂
?α₃
?α₄
✓α₅
✓α₆
```

This notation is declarative; no external glyph interpreter execution is claimed.

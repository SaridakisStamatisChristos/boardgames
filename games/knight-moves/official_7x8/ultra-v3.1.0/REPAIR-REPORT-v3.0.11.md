# Knight Moves Ultra v3.0.11 — JavaScript branch-coverage repair

## Scope and evidence
Baseline: v3.0.10. This pass targets the previously unmet 95% JavaScript branch coverage requirement without excluding additional production modules. Coverage uses the existing Node/V8 instrumented test suite. OmO/Cognitive Expansion/Trillion workflows are applied as bounded in-session reasoning and verification, not independently hosted execution agents.

## Reproduced defects and fixes
1. `cli.js`: a raw position carrying an invalid match marker (`version:1, first:0, moves:null`) was silently treated as a position. Reject malformed match markers consistently with Ultra CLI.
2. `parallel.js` and `native_parallel.js`: a null worker message threw before the error boundary due to parameter destructuring. Validate envelopes and controls within the boundary; emit a structured error and remain able to accept a subsequent valid request. Both worker entrypoints were reproduced on the baseline and tested using actual workers.

Nine additional tests in `test_repair11.js` cover CLI default paths and proof output in isolated temporary directories, real worker malformed messages and recovery, score agreement and terminal cases, callback failure propagation, proof verification and tampered terminal claims, training/promotion invalid evidence, malformed match markers, invalid controls, interrupted/missing self-play and synchronous/asynchronous cleanup failures. The previous test suite is retained.

## Measured coverage
| Metric | Baseline (fresh) | Final consolidated |
|---|---:|---:|
| JavaScript lines | 99.71% | 100.00% |
| JavaScript branches | 92.90% | 96.29% |
| JavaScript functions | 97.67% | 98.70% |
| Node tests | 119 | 128 |

The standalone coverage run measured 96.34% branches; the lower fresh consolidated result (96.29%) is the release figure. The npm coverage command now enforces both 95% line coverage and 95% branch coverage; it uses the same production-module scope as the baseline. This is aggregate coverage, not a guarantee of 95% in every individual file. Remaining lower-coverage modules include both benchmarks, CLI and Ultra CLI, and proof-number search. Browser execution-range coverage is separately measured and remains below 95%.

## Verification
- Consolidated `verify_release.sh`: exit 0, including 128/128 Node tests, native sanitizer checks, ten browser scripts and Python training checks.
- JavaScript targeted mutation campaign: 27/27 detected, zero surviving mutants and zero infrastructure failures. The three new mutations restore malformed match acceptance and both unsafe worker destructuring boundaries. This is targeted, not exhaustive mutation testing.
- Full-depth benchmark scores: legacy 12/12 and Ultra 16/16 matches; exit 0.
- Native: 100% lines/functions, 96.50% branches, 98.72% regions.
- Python: 99.08% statements, 95.51% branches.
- Browser UI: 100% observed physical nonblank lines, 87.50% observed execution ranges. Direct local-file navigation remains restricted in the test environment; injected offline-document gameplay tests passed.
- SHA-256 preservation checks passed for engine.js, advanced.js, ultra.js, ui.js, native/engine.cpp, native/knight.wasm, native/knight-native, model.json, policy-model.json and opening-book.json.

## Reproduction
From the release root: `npm test`, `npm run coverage`, `npm run mutation`, `bash verify_release.sh`. Full logs, baseline witness, coverage reports, mutation results, benchmark records, hashes and exit statuses are in `evidence/repair11/`. The prior release is retained unchanged as rollback baseline.

## Limits
No new engine-strength tournament, global proof of game optimality, or fresh independent full-position oracle campaign was performed. No claim of exhaustive software correctness or worldwide playing-strength superiority. The release meets the aggregate JavaScript branch gate; the browser execution-range gap and several individual JS module gaps remain. Python mutation testing was not rerun as part of this targeted JS campaign.

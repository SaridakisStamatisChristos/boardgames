# UI verification repair pass

## Defects reproduced and repaired
- Tournament results generated with a different seed were accepted if the worker rewrote the configuration and recomputed summary. Final reports now independently regenerate and compare the seeded openings.
- Progress messages could advertise more moves than the configured maximum. The controller now rejects oversized move arrays before changing progress state.

## Local verification
- Protocol tests: 21/21 passed, including explicit fault-injection tests for the three previously surviving defensive guards. The reentrant tests use deliberately instrumented adapters; real structured-clone worker messages do not contain getters.
- Curated UI mutants: 32/32 detected, including both new defect-specific mutations. The runner now fails closed if any curated mutant survives or fails inconclusively.
- AST UI mutation inventory: 844 generated candidates (344 game, 287 Studio, 213 tournament). Fixed stratified sample: initially 4/12 detected; after strengthening assertions, 12/12 detected. No claim is made that the other 832 are closed.
- Linux Chromium process-tree PSS: 15 measured cycles after 3 warm-ups, 3 completed workloads per cycle plus cancellations. 8 processes before/after; 143 URLs created and revoked; zero page errors; +6,808,576 bytes PSS, below the predeclared 91,402,035-byte bound. This is bounded observation, not proof of no memory leaks.
- Historical 838-candidate core evidence validated using its archived controller inputs; core production modules unchanged.
- Standalone bundle check passed.

## CI
Current CI removes stale checked-in reports before generating artifacts. Curated UI mutation closure, the strict 12-mutant AST sample, and Linux process-tree PSS are now mandatory in the Chromium job. Full AST inventory runs can be enabled by the PR label `quixo-full-ui-ast` or the workflow-dispatch input `full_ui_ast`. The eight-shard summary reconciles every candidate; survivors, timeouts and inconclusive outcomes remain distinct. A green diagnostic inventory job means execution completed, not that every mutant was detected.

Local commands (Node 22.16.0, TypeScript 5.8.3, Python 3.13, Playwright 1.57.0):
```sh
python build.py --check
python ui_protocol_test.py
python ui_mutation.py
python ui_ast_mutation.py --per-file 4 --strict
python browser_process_test.py
python ui_ast_mutation.py --all --shard 0/8 --output evidence/ui-inventory-0.json
```

The seeded-opening check recomputes opening generation on the main thread once per final valid report. This strengthens reproducibility validation but adds bounded CPU work proportional to the configured opening workload.

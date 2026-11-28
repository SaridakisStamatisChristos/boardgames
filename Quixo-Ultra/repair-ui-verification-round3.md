# UI mutation verification — round 3

## Verified predecessor

GitHub Actions run [46143474392](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46143474392) completed all 13 jobs. Its reconciled 844-candidate inventory contained 642 detections, 197 survivors and five runtime errors. No closure claim is made. The exact predecessor outcomes have been reconstructed from the eight shard logs and preserved in evidence/ui-inventory-round2-baseline.json with source, generator and test provenance.

## Expanded behavioral tests

The production controller files, standalone HTML and AST candidate generator are unchanged. The protocol baseline now passes 57 scenarios (previously 48). Added scenarios cover exact search budget/depth boundaries and fallback ownership, computer-mode undo and recovery, keyboard focus and preview controls, Academy labels and failed/solved puzzle state, full Studio geometry and visible cell semantics, valid and malformed proof/rank boundaries, malformed worker result handling, Tournament progress sequencing, report export lifecycle and malformed messages.

A staged local replay of the 202 previously open IDs is diagnostic. At the observed intermediate checkpoint, 123 had been replayed: 64 detected, 58 survived and one runtime error. This is not a complete new campaign score.

## Source-bound regression gate

The new checker compares the full current ledger with the frozen round-2 ledger, refusing source, bundle, generator, count, duplicate-ID or inventory mismatches. It fails if any of the 642 prior detections is lost, even if the total detected count improves. The checker passes five focused unit tests; the existing snapshot regression and standalone build checks also passed.

The full eight-shard CI inventory will produce the authoritative current score and regression report. A changed production source or mutation generator requires an explicitly reviewed rebaseline; no silent cross-inventory comparison is allowed. Remaining survivors and runtime errors are not counted as detections.

# UI mutation verification — round 2

## Fixed prior inventory

The completed run [46142108257](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46142108257) passed all 13 jobs and reconciled exactly 844 generated UI AST candidates: 330 assertion detections, 506 survivors, 8 runtime errors. Completion is not closure. The controller files and standalone bundle are unchanged in this round; candidate generation and selection are unchanged.

## Test expansion

The real-DOM baseline grew from 21 to 48 scenarios, including differential game replay/undo through a terminal state, complete source/insertion geometry, AI ownership and budgets, Academy tier navigation and tactical continuation, Studio editing and PV presentation, malformed rank and proof fields, malformed tournament report fields, timing and outcome boundaries, and real execution of the actual generated game/Studio/Tournament worker blobs. Worker deadlines and unexpected runtime errors are not converted into assertion detections. No core tests or previous protocol assertions were removed.

A staged local replay selected the first twelve open game candidates and first twelve open Studio candidates from shard 0, plus the ten open tournament candidates in shard 0 and the first two from shard 1. Initial expansion detected 18/36. Subsequent expansion detected 34/36; the final soft-time fractional-attempt test detected tournament-ui-11. The last candidate, tournament-ui-154, survived. These staged results do not replace the complete inventory run.

Replay IDs:
- app-17, app-25, app-33, app-49, app-57, app-81, app-89, app-97, app-113, app-129, app-137, app-145
- studio-ui-33, studio-ui-41, studio-ui-65, studio-ui-73, studio-ui-89, studio-ui-97, studio-ui-105, studio-ui-113, studio-ui-129, studio-ui-137, studio-ui-145, studio-ui-153
- tournament-ui-10, tournament-ui-18, tournament-ui-50, tournament-ui-74, tournament-ui-90, tournament-ui-106, tournament-ui-122, tournament-ui-130, tournament-ui-154, tournament-ui-162, tournament-ui-11, tournament-ui-19

### Remaining candidate equivalence

tournament-ui-154 changes the first OR in `if(!m||w||...)` to AND. In the structured-clone worker-report domain, a null/undefined move still throws at the next property access, which the surrounding catch converts to false. A falsey primitive still fails the turn check. If w is nonzero, the prior valid replay has established a winning line; the independent array engine rejects all subsequent applications to a terminal board, again caught as false. For ordinary truthy move objects with w=0 both guards continue to the remaining validation. This is a source-specific analytical candidate under the ordinary data and unchanged engine assumptions, not a machine-certified equivalence or an exemption from the raw score.

## Verification infrastructure repair

An intermediate replay was accidentally run while a subsequent test was being appended. The original runner recorded a test hash but imported live source for each child, so six results were correctly classified as inconclusive because the test names drifted. They are not credited.

The repaired runner copies all nine relevant files into a private temporary directory and runs the generator and every child from that directory. The report binds all input hashes; both the source checkout and the snapshot are rechecked before a ledger can become complete. The new unit test verifies snapshot immutability and drift rejection. CI now runs that test and compares full input hashes across all eight inventory shards.

Local baseline: 48/48; snapshot regression: pass; standalone build: exact; archived 838-candidate core evidence: unchanged and validated. Complete current-source mutation results must come from the frozen replay and new CI run, not the earlier green run. The full 844-candidate campaign remains diagnostic, and no new raw score is asserted until it completes.

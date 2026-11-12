# Knight Moves research — permanent continuation checkpoint

**Checkpoint ID:** KM-001
**Date:** 2026-11-12
**Repository:** SaridakisStamatisChristos/boardgames
**Canonical project directory:** games/knight-moves
**Runtime:** Python 3.11 or newer, standard library only.

## State saved to GitHub

- knight_moves.py — validated immutable board states, two legal action classes, sphere-hop graph and terminal-stop logic, bounded minimax, symmetries and stable IDs.
- generate.py — seeded random layout sampling, symmetry deduplication, unique first-move checking, manifest reporting.
- cli.py — command-line runner for a position JSON file.
- tests/test_engine.py — nine local tests, all passed.
- data/example.json, data/puzzles.jsonl, data/puzzles.manifest.json — ten generated one-ply puzzles, 22 candidate layouts sampled with seed 20261112.
- .github/workflows/knight-moves.yml — committed automated tests and byte-for-byte sample regeneration.

## Evidence labels

**EXECUTED LOCALLY:** nine unit tests passed. Ten sample records were generated and rechecked under the current explicitly chosen interpretations.

**NOT YET ESTABLISHED:** official starting geometry, exact rules for obstructing friendly blocks and off-axis lines, reachability of any synthetic puzzles from the official setup, full-game theoretical outcome, exhaustive puzzle count, and independent verification of all generated content.

**Solver semantics:** +1 means a win is forced within the specified number of plies, -1 means a loss is forced in that horizon; zero means unresolved, not a proven draw. Sphere passes can comprise multiple jumps within one ply. No-move and repetition conventions are not asserted beyond the manufacturer source.

## Reproduce and continue

1. Open boardgames/main and review the README and code in this directory.
2. Run: cd games/knight-moves && python3 -m unittest discover -s tests -v
3. Run: python3 generate.py --samples 300 --target 10 --depth 1 --seed 20261112 --output data/regenerated.jsonl
4. Compare both generated files with their archived names (puzzles.jsonl and puzzles.manifest.json), byte-for-byte.
5. Verify original setup from printed sheet or photographed board; resolve the marked rule ambiguities before running official-reachability analysis.
6. Develop an independent reference oracle and legal-play position sampler. Search for verified three-ply forced-win positions.
7. Commit every substantive change, dataset, results manifest and checkpoint to the boardgames repository. Preserve the original KM-001 artifacts for provenance even if updated rules invalidate them.

## Next milestone

KM-002: visually source-confirmed board geometry and opening, independently checked move generator, reachable-state samples with legal move witnesses, bounded three-ply tactical catalogue.


## Addendum KM-001b — second preserved solver milestone (2026-11-12)

**Added to main:** generate_deep.py, tests/test_reference.py, data/three_ply.jsonl, data/three_ply.manifest.json, plus expanded CI. The project now includes **13 executed local passing tests**. The first sample has ten one-ply layouts. The second sample has eight distinct three-ply wins with no one-ply win; an explicit response certificate covers every opponent reply after each selected unique first move.

**Exact seed and sample:** 10268; 155 positions sampled; 61 candidates had no immediate win; 24 had a provable win within three plies; eight had a unique winning first resulting move and were accepted. These samples are NOT certified reachable from the official opening.

**Verification:** local test suite passed, independent sphere-path checker matched the production generator on the tested examples, and an independent shallow minimax oracle matched on the tested examples. GitHub Actions is configured to replay both datasets byte-for-byte and should be checked on the latest commit.

**Next milestone unchanged:** confirm physical rules/setup from primary-source diagram before any official total-state or total-puzzle enumeration; then generate puzzle positions exclusively by certified legal playouts and record reachability witnesses. Preserve both KM-001 and KM-001b data without silent replacement.

## Addendum KM-002 — exact bounded-coverage infrastructure, 12 November 2026

**State preserved on main:**
- coverage.py — exact combination ranking/unranking; interval-based partition of the 2,070,891,279,072 nominal five-block layouts (in the provisional 7×7 model); exhaustive 50 sphere-and-turn assignments per layout; one-ply classification and SHA-256 manifests.
- audit_coverage.py — gap, overlap, source-byte verification; target scope completeness and explicit no-global-claim flag.
- reachability.py — legal-play BFS from a provided JSON state, with parent move witnesses and explicit incomplete-depth handling on budgets.
- tests/test_coverage.py and tests/test_audit.py — rank/unrank inverse, denominators, one-ply independent replay, reachability witness replay, budget stop, shard overlaps/gaps/missing-data rejection. Combined total: 21 local passing unit tests.
- data/coverage_demo.manifest.json — 16 fully enumerated layouts, 800 nominal assignments: 160 terminal, 320 non-winning in one ply, 320 one-ply wins.
- data/reachable_demo.manifest.json — 419 states through depth two from a synthetic initial state.
- CI workflow runs regenerate the underlying JSONL and verify SHA-256, manifests, and bounded coverage. Do not infer global exhaustive solving.

**Official-game correctness is BLOCKED by** independent confirmation of physical board dimensions, original opening layout (Figure 1), and the precise sphere-line-of-sight rule. The 7×7/5+5 model is provisional. Manufacturer: https://familygamesamerica.com/mainsite/web_cache/FGA/BOARD_GAMES/consumerPDF/3-164804287379.pdf . The manufacturer's product page contradicts itself by saying 10 total cubes and 'six' cubes per side; other sources differ on board geometry. Treat user-supplied photograph as definitive for the physical version.

**Next:** after geometry is established, branch/version rules as KM-003 rather than silently changing past samples. From a *verified* opening, generate legal-play witnesses, deduplicate with care, and enumerate tactic classes by fixed ply. Design scalable distributed interval shards and verify coverage using audit_coverage.py. Preserve KM-001 and KM-001b samples even if they become deprecated. Each milestone must be committed with tests, manifests, and checkpoint.

## Addendum KM-002b — three-ply exact state graph

Committed data/reachable_depth3_demo.manifest.json, SHA-256 ed2f6473d2d5c1abe12764677645b217bdfa0db88f2dba4bd1bb28e19bcbe302 for reproducible 5,178-row legal-play graph from the existing synthetic example. BFS depth counts: 0:1, 1:23, 2:395, 3:4759; 8,841 explored move edges. Local replay checked every state and parent move. GitHub CI was updated to reconstruct the dataset and verify every parent witness from first principles. Still not source-verified official opening.

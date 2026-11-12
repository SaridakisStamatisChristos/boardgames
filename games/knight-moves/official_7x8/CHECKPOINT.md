# KM-003 — official 7 × 8 Knight Moves preservation checkpoint

Date: 12 November 2026
Repository: SaridakisStamatisChristos/boardgames
Canonical directory: games/knight-moves/official_7x8
Model: FGA-KNIGHT-MOVES-7x8-2026-11-12

## Source correction, mandatory on every continuation

A user-supplied photograph of the manufacturer's original instructions confirms **7 columns and 8 rows**; Figure 1 gives the starting formation: white b1–f1, sphere d1; black b8–f8, sphere d8. Manual Note 3 prohibits crossing an **opponent** block when passing a sphere. Crossing friendly blocks without landing is permitted. The earlier 7x7 model and all-block-interference mode are **inapplicable** to the user's real game.

Do not overwrite, reuse, or count the earlier 7x7 datasets and reports as if they represented official 7x8 positions. They remain historical artifacts in the parent directory.

## Versioned official artifacts

- engine.py: 56-cell state validation, official start, legal knight/block moves, friendly-transmissible sphere passes, terminal goal, minimax, symmetries, canonical IDs.
- data/official_opening.json: Figure 1 source-verified placement.
- cli.py: command line solution explorer using official source-backed defaults.
- reachability.py: exact legal-play BFS, with parent move certificates and incomplete search caps.
- coverage.py: exact indexed one-ply census of explicit nominal state shards.
- audit_coverage.py: SHA-256 verification, gaps/overlaps detection, and explicit target-interval completeness gate.
- tests/test_official.py: 15 local/CI source-based checks.
- .github/workflows/knight-moves-official.yml: GitHub Actions; run 43200175233 completed successfully.

## Corrected combinatorial bound

2 × 5 × 5 × C(56,5) × C(51,5) = 448,648,848,648,000 nominal assignments before reachability, symmetry and terminal-state filtering. This is a mathematical state denominator and NOT the number of unique puzzles.

## Still unresolved

- Published rules don't define repetition/no-move draw conventions needed for solving infinite cycles.
- The solver's straight-line pass uses lattice-center collinearity. The phrase "any direction" should be documented if further geometric interpretation is needed.
- The complete reachable game state graph, the global number of unique valid puzzles and any exhaustive perfect-play solution remain uncomputed.

## Next milestone KM-004

1. Run bounded BFS from the exact Figure 1 opening and publish a reproducible manifest (states per ply, exact counts, SHA-256, witness replay), explicitly scoped to completed depths.
2. Add reachable-only, symmetry-deduplicated puzzle extraction and opponent-response certificates.
3. Engineer disk-backed checkpoint/resume and distributed enumerators if necessary. Avoid reporting a partial shard as global coverage.
4. Save all major progress in GitHub with code, tests, results manifest, and this checkpoint. Preserve the 7x7 historical branch of evidence unchanged.

Reproduction commands:

    cd games/knight-moves/official_7x8
    python3 -m unittest discover -s tests -v
    python3 reachability.py --initial data/official_opening.json --depth 2 --max-states 30000 --output data/reachable_generated.jsonl

## Addendum KM-003b — verified source-opening three-ply census

Official GitHub workflow run 43200651624 succeeded. The exact state graph through depth 3 from the source-verified Figure 1 opening contains **3,835** distinct states (depth counts 1, 18, 324, 3492) reached by **6,606** generated legal move edges. Every node's parent move was replayed. Output digest SHA-256: 2f966287a94345ea427e361ea29ab9e85c1bcd62d52b0ab2634181d0d88aab3c. The exact result has been frozen in data/official_depth3.manifest.json and added to the GitHub Actions reproducibility gate. Search completed through the requested horizon without resource cap.

The next task is to extend certified reachability to greater depth using scalable checkpoints. Once reachable candidates exist, produce unique forced-win puzzles from **verified reachable states**, with certificates covering all possible opponent replies and a separate symmetry audit. A full-game census has NOT been completed.

## KM-004 — preserved reachable tactical puzzle census (2026-11-12)

**Latest verified source-correct milestone:** 120 seeded, forward-biased legal playouts of up to 20 plies from Figure 1, seed 20261112. Exact count within the sampled set: 2,237 distinct reachable board+turn positions (2,229 nonterminal), 2,196 distinct nonterminal symmetry classes, and **425 distinct forced winning positions** by the specified 1-/3-ply criterion. These break down to 57 immediate-win puzzles and 368 no-immediate-win forced 3-ply puzzles. Of the 425, **220 have a unique winning first resulting move** (57 one-ply and 163 three-ply). The other 205 three-ply puzzles offer multiple winning first moves. Counts are exact for the **sample**, NOT the full reachable game.

**Files and audit:** new puzzle_count.py and tests/test_puzzle_count.py; dataset data/puzzle_count_120x20_seed20261112.jsonl (425 records, 691355 bytes), frozen manifest data/puzzle_count_120x20_seed20261112.manifest.json; SHA-256 5338cdcd032e700bfab6a815ca6709ade15dddafef17df03f762ba80719ff20d. Every puzzle has an opening move witness, solution, and full opponent-reply certificate when classified three-ply. The GitHub workflow verified all records, ran 20 passing unit tests, and committed the dataset in commit 41ed7dc. Verification run: https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/43202547301.

**Mandatory continuation:** preserve the exact model, seed, files and hashes above. Do not convert sampled counts into theoretical full-game totals. Build additional reachable-state counts, preferably exact depth-scoped searches on disk with restartable checkpoints and explicit coverage fractions, plus an independently implemented geometry oracle for all-square blocking semantics. Only call a new count 'exhaustive' when all indices/frontier states in the declared scope are checked and independently attested.

**Reproduce:** cd games/knight-moves/official_7x8 && python3 puzzle_count.py --rollouts 120 --max-plies 20 --seed 20261112 --output data/replay_puzzle_count.jsonl ; cmp data/puzzle_count_120x20_seed20261112.jsonl data/replay_puzzle_count.jsonl.

**Next KM-005:** scalable exact reachable-game prefix enumeration and puzzle filtering, with permanent source data, all-reply certificates, deduplication and an editorial difficulty audit. No promises about global total until completed.


## KM-005 — final one-shot mathematical count and claim boundary (2026-11-12)

The user requested a full total without repeated messages. We computed and preserved the exact mathematical **7×8 position space** rather than inventing a full forced-win puzzle count.

**Exact arithmetic:** all nominal positions (pieces and turn): **448,648,848,648,000**. Nonterminal (neither sphere already won): **343,624,231,805,400**. After identifying four legal-goal-preserving symmetries (including player swaps and the side-to-move flag): **85,906,064,500,164** nonterminal symmetry orbits. Burnside calculation uses **26,195,256** left-right-fixed nonterminal states and zero fixed states for player-swapping reflections due to turn change.

**Evidence:** count_all_positions.py, tests/test_all_positions.py, ALL_POSITION_COUNT_PROOF.md; 25 tests passing on GitHub Actions run 43203723010. This proof computes **all nominal placement classes**, not reachable states or tactical puzzle solutions. The 425 sampled winning puzzles found at KM-004 remain a separately verified, strict lower bound on a distinct tactical class under its exact seed/sample conditions.

**Critical unresolved total:** an exact global count of legal-play-reachable, strategically solvable puzzles (with specified win predicate) has NOT been computed; the manufacturer's rules have not specified repetition/no-legal-move adjudication. It would be false to present the 85.9 trillion figure as a count of solvable puzzles. The requested no-iterative-messaging objective does not authorize claims without proof.

**Preservation:** future software work must treat this count as a fixed combinatorial reference and must not conflate it with a census of reachable game-theoretic positions. Earlier 7×7 data remain historical and invalid for the real 7×8 edition.

## KM-006 — independently SANDBOX-TESTED solver, 12 November 2026

A separate independent Python 7x8 bounded adversarial solver was written and executed in an isolated Linux sandbox. Its precise source files, tests, validation harness and outcome report were committed to the repository under **independent_sandbox_km006/**. The earlier official solver and historical data were preserved without overwrite.

**Measured sandbox results (Python 3.13.5):** 15/15 independent tests passed; exact legal-play BFS from official Figure 1 opening through 3 plies yielded 3,835 distinct states, with depth counts 1, 18, 324, 3492 and 6,606 legal transitions. The solver checked all 17 replies to a uniquely winning 3-ply move (block f6-g8); an independent geometry reference agreed on 250 legal-play sampled states. A 5-ply stress test exhausted its 10,000-node budget and correctly returned UNKNOWN rather than claiming a win/loss/draw.

**GitHub:** independent source/test byte SHA256 checks and full replay passed on Python 3.11 and 3.13 in run https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/43206010481.

**Preserved files:** independent_sandbox_km006/sandbox_solver.py; independent_sandbox_km006/sandbox_validation.py; independent_sandbox_km006/tests/test_solver.py; independent_sandbox_km006/data/official_opening.json; independent_sandbox_km006/data/sandbox_validation.json; independent_sandbox_km006/README.md; plus .github/workflows/knight-moves-sandbox-km006.yml.

**Claim boundary:** This is a tested BOUNDED tactical solver, not a proof of the number of all reachable solvable puzzles. A global result requires the complete reachable game graph and an explicit no-move/repetition convention. The 85.9 trillion figure is a complete NOMINAL position-orbit count, not a solvable-puzzle count.

All future substantive solver improvements must continue to be committed and tested, keeping KM-001 to KM-005 datasets and documentation intact.


## KM-007 — Claude C++ solver audit, correction and cross-model verification (2026-11-12)

**Preserved on main:** [claude_cpp_km007/](claude_cpp_km007/README.md), containing the original user-supplied Claude C++ solver, a separately corrected engine, an independent Python geometric oracle, and a reproducible GitHub Actions workflow. All KM-001 through KM-006 source code, fixtures, provenance and published nominal-count mathematics remain untouched.

**Bugs and modeling differences:** The original C++ search failed to terminate when a player won on the preceding move; an independently constructed 5+5-block terminal witness demonstrated 14 invalid post-win nodes. The repaired C++ returns the correct losing score immediately in one node. The original perft incorrectly pruned positions where an immediate win was available but not yet taken; this was repaired. The original C++ allows queen-direction sphere passes only; the corrected version supports both \`--geometry any\` (current official Python model) and \`--geometry queen\` (Claude comparison), with explicit caution that the manufacturer does not unambiguously settle off-axis passes. The repaired command-line interface requires five blocks per player; the historical figure diagnostic fixture with an extra white block must not be mistaken for an official physical state.

**Evidence:** Locally compiled with GCC 14.2.0, original 8 tests and repaired 18 tests passed. An independently written cross-product geometric oracle compared every legal move on 1,690 distinct, legally reached states from the exact manufacturer Figure 1 opening, checking BOTH geometry variants; all 3,380 complete move-set comparisons agreed. C++ also reproduced the previously archived three-ply forced-win scenario with best first move \`f6-g8\`. This is strong finite experimental evidence, not a formal full-state proof.

**Independent CI verification:** [Knight Moves C++ KM-007 audited solver run 43210860695](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/43210860695) **completed successfully**: both source versions compiled, both selftests passed, short-depth perft and a known three-ply tactic passed, and the reproducible opening-reachable differential test passed.

**Claim boundary:** This milestone does **not** complete the game graph or enumerate every reachable winning puzzle. The fixed mathematical counts from KM-005 remain nominal-position totals; the global strategic-puzzle count is unresolved. C++ repetition-as-draw is an explicit, unverified rules convention. Future exact enumerations must declare their geometry, winning criterion, repetition convention, and coverage boundary.

**Reproduce:** \`cd games/knight-moves/official_7x8/claude_cpp_km007\`; then follow README.md; do not overwrite historical source.

## KM-008 — defective Claude original deleted; manufacturer rules image preserved (2026-11-12)

**Owner request:** delete faulty Claude originals from the active repository and add a Markdown rules document illustrated with the owner's photographed instruction sheet. Executed by removing `claude_cpp_km007/knight_moves_solver_claude_original.cpp` from the active main branch; the independently repaired, playable C++ `claude_cpp_km007/knight_moves_solver_km007.cpp` remains. The current CI workflow no longer relies on the defective file. This was a normal Git file deletion, not an irreversible history rewrite, so older commits retain their historical snapshots.

**Official rules documented:** `OFFICIAL_RULES.md` includes the manufacturer photo `assets/knight_moves_instruction_sheet.png`, a 7×8 Figure 1 opening diagram (White b1-f1/d1, Black b8-f8/d8), moves and passing rules, enemy-only sphere blocking, terminal victory, and explicit unresolved repetition/no-moves conventions. The attached image is an optimized crop of the owner-supplied screenshot, retaining all text and diagrams (Figures 1–4).

**Corrected play engine:** KM-007 tested interactive human win, AI win and terminal loading. KM-008 retains and uses only that C++ version. Previous rule interpretations and historical findings are preserved as research records without claiming the defective source remains a current executable.

**Continuation:** keep source fidelity anchored to OFFICIAL_RULES.md; maintain the C++ playable engine, Python cross-checks, and exact count claim boundaries. Do not restore the original defective file by routine generated bundle uploads. Check both code and documented rules as separate reproducibility gates.

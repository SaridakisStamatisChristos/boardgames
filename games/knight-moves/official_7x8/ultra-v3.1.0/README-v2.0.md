# Knight Moves Forge 2.0

Complete offline game plus an executable research toolkit. The original v1.3 rules engine and reference search remain intact. The browser game has no dependencies, network requests, API keys, or installation. Both the research engine and its command-line tools use only Node.js standard-library modules (Node 18+). No GPU required.

## Play

Open `KnightMoves.html` in a modern browser. Choose either strict passing geometry and one of three engine modes. Select New match to reset immediately. The default is **Forge optimized classical**. Neural hybrid and empirical opening-book use are explicitly optional. The five existing difficulty levels remain available. Match exports retain version 1 compatibility; previous exports with invalid arbitrary-angle geometry remain rejected. The book is bypassed for repetition-aware play. The game uses a single background browser Worker; multi-core root search is available through the CLI only.

## Rules and contract

7 columns × 8 rows; five blocks per player; one sphere per side resting on a friendly block. Either move a non-sphere-bearing block to an unoccupied knight destination or pass a sphere along one or several unobstructed legal lines through friendly receivers. No captures, arbitrary angles, or repeated receivers within a route. Reaching the opposing end rank wins immediately. A side with no legal move loses; optional threefold repetition is supported in gameplay/search. Bounded proof search and retrograde explicitly use the no-repetition rule; closed recurrent positions are draws under infinite-play semantics, not threefold adjudication.

## Source architecture

| File | Role |
|---|---|
| `engine.js` | Frozen v1.3 rules and classical reference search |
| `advanced.js` | Split 28-bit occupancy masks; precomputed knight destinations and line masks; BFS receiver graph; collision-free state key; PVS/alpha-beta, iterative deepening, history and killer ordering, bounded TT; 12-feature evaluation and optional 12→16→1 neural hybrid |
| `parallel.js` | Node worker-thread root split, complete fixed-depth result or legal depth-one fallback |
| `lab.js` | Seeded self-play, paired tournaments, linear-weight tuning, neural SGD, game-level holdout, opening statistics, feature and conjunction mining |
| `solve.js` | Bounded AND/OR proof generation, independently replayed proof verification, budgeted graph retrograde, export and probe of partial or closed tablebases |
| `cli.js` | Research commands, JSON I/O |
| `model.json`, `opening-book.json` | Trained experimental model and empirical book |
| `ui.js`, `template.html`, `build.js` | Complete existing interface plus engine selection; standalone builder |
| `test_*.js`, `test_*.py` | Reference, compatibility, optimized, research and browser regression tests |
| `evidence/` | Raw self-play, model and tuning experiment metrics, benchmark, tests, sample certificates and partial tablebase |

### Engine semantics

The optimized classical score exactly preserves the eight weighted v1.3 non-threat features plus immediate threat bonus; three additional features are available for experiments. Two 28-bit lanes avoid JavaScript's 32-bit bitwise truncation of the 56-square board. The TT identity is exact, not probabilistic Zobrist hashing. A state consists of two disjoint occupancy masks, sphere locations, side to move and passing geometry. Transpositions store bounds at a matching depth; mate scores are normalized by ply. With repetition-aware history, TT is disabled. PVS re-searches a promising null-window result. The terminal checks and frontier immediate-win check are retained. The time limit is cooperative; a deadline-interrupted iteration is discarded, leaving a legal previous result or fallback. A node limit can be set through the JS API. Principal variations are legal TT-derived lines, not necessarily full or independently proven lines. The model uses normalized feature differences, antisymmetrized inference and a 25% blend with classical score, with terminal wins/losses remaining authoritative. Learned weights are not default.

## Commands (no npm install)

```sh
node build.js
node --test test_engine.js test_compat.js test_forge.js
node benchmark.js
node cli.js help
node cli.js search 7 2500
node cli.js search 10 6500 recovered-match.json
node cli.js parallel 5 15000 4
node cli.js search-model model.json 7 2500
node cli.js selfplay 1000 2 17001 games.json
node cli.js train games.json trained-model.json 20
node cli.js duel trained-model.json 24 2
node cli.js book games.json generated-book.json 3
node cli.js book-move generated-book.json
node cli.js patterns games.json
node cli.js mine games.json
node cli.js tune 4 8 2 tuning.json
node cli.js search-weights tuning.json 6 3000
node cli.js solve 1 100 evidence/tactical-position.json proof.json
node cli.js verify proof.json
node cli.js retrograde 200 evidence/tactical-position.json tablebase.json
node cli.js probe tablebase.json evidence/tactical-position.json
```

A position argument accepts a JSON state (`blocks`, `balls`, `turn`, `geometry`) or a compatible match export. The commands have explicit resource limits. Increase them intentionally for research. The browser includes the model/book embedded at build time; replace the JSON files with your own validated versions and rerun `node build.js` to update the game. A tablebase export records proven wins/losses and closed-graph draws, but is a generated research artifact rather than an independently verified certificate. Verify bounded proof certificates with `verify` before relying on them. A capped search returns unknown, never a false draw. No full-game solution or comprehensive endgame database is supplied.

## Reproduction

The included experiment uses 384 shallow depth-two games, seeds 17–400, alternating geometry and first mover, random first four plies and 4% random exploration afterwards. All training outcomes are from actual completed games (threefold draws included). Games 0–287 form training; 288–383 are untouched by training. Training labels are outcome relative to side-to-move. The neural network fits MSE with shuffled SGD, symmetric augmentation, 20 epochs, seed 9. To reproduce the release model/book:

```sh
node cli.js selfplay 384 2 17 evidence/games.json
node cli.js train evidence/games.json model.json 20
node -e "let g=require('./evidence/games.json');let b=require('./lab').book(g.slice(0,288),2);require('fs').writeFileSync('opening-book.json',JSON.stringify(b,null,2))"
node cli.js duel model.json 24 2
node cli.js tune 3 6 2 evidence/tuning.json
node cli.js mine evidence/games.json
node build.js
```

The hybrid tournament starts with fresh seeds 900000 onward; paired games share opening conditions and swap candidate color. Each game is capped at 100 plies; capped games are reported separately, not relabeled draws. The tuning experiment uses independent seeds 700000 onward, with a separate 800000-series holdout; its selected weights are not promoted to default. The opening book uses only training games and a minimum of two visits per entry. Association mining tests candidate single/pair feature predicates on held-out games; correlations are not causal or proof of strategic strength. `evidence/pilot/` preserves initial small experiment, including the failed hybrid.

## Executed evidence and limitations

See `evidence/benchmark.json` for exact hardware/runtime, state inputs, per-position timings, node counts and scores. The measured depth-five benchmark consists of 12 reachable positions across both variants, medians of three trials per position, alternating run order. All 12 scores agree. This is a local benchmark, not a universal speed or strength claim. The hybrid improved in one shallow held-out tournament but its outcome prediction MSE remains slightly worse than the heuristic on held-out samples. Do not equate 48 games with established Elo or mastery. Full-strength performance, cross-machine speed, native/WASM ports, neural training at scale, browser multi-core and solving the complete game are unverified or not implemented. Direct file:// navigation was blocked by the test environment; the exact HTML was tested by injection into Chromium. Local storage persistence across file reload remains unverified. No external servers contacted during game tests.

The code is an independent fan implementation; no claim of official endorsement, novelty, or world-best strength. The user's original v1.3 artifact remains unchanged. Browser tests require Playwright and a Chromium executable (`/usr/bin/chromium` by default); only optional testing needs those dependencies.

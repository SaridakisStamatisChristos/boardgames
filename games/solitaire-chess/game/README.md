# Capture Atlas — offline game v2

A self-contained browser game for the **canonical 28,000** Capture Atlas positions plus the **380,390** solvable four-piece mirror classes. No npm dependencies, web server, account, or internet connection at runtime.

From the repository root (Python 3 and, for tests, Node.js 20+):

```sh
python games/solitaire-chess/game/build.py
node games/solitaire-chess/game/test.cjs
```

Open `games/solitaire-chess/game/dist/capture-atlas.html` in a browser. The generated HTML contains the full catalog, UI and engine; keep the source directory and canonical CSV shards for rebuilding. The separate JSON is for verification and tools. GitHub Actions also packages the standalone HTML and source.

## Full edition and workshop
The default build regenerates the canonical four-piece census using the existing exhaustive Python enumerator, or accepts the archived gzip via `--census PATH`. The output embeds compact board strings, retaining census ordering and IDs. For fast builds without the census, use `--atlas-only`. The full library contains 408,390 entries across two collections; 4,000 overlap under horizontal reflection, leaving 404,390 distinct layouts. Progress is collection- and rule-specific, not deduplicated across collections.

The workshop supports a blank board or editing the current board, placement/erasure, FEN4 import, validation, and generation of 2–10-piece puzzles by reversing legal captures. Generated puzzles have a constructive winning witness; they are not uniformly sampled or guaranteed novel. Custom layouts can be unsolvable and are not recorded as catalog clears.

Analyze position counts ordered winning capture sequences using BigInt, counts winning initial moves, and estimates structural difficulty from the probability of winning by uniformly random legal choices. This probability is calculated in floating point; difficulty bands are heuristic, not human-calibrated. Exact counting is bounded to 50,000 distinct states; exceeding that limit reports an incomplete analysis rather than an invented result. Analysis marks an attempt assisted.

## Play
Click a piece, then a highlighted legal capture. Use undo/redo, restart, exact hints, solve step, card number, piece-count filter, random, next and next unsolved. Progress is stored locally when supported by the browser; it is separated by rule mode. Hints and solve-step mark the current attempt assisted; assisted wins do not count as unassisted clears.

Archive mode preserves a king if present, matching the published solution convention; uncheck it to use basic capture rules (king can be captured). No check, promotion, turns or noncapture moves. A legal but losing move is allowed. The solver searches the current board with memoized depth-first search; each move removes one piece, making cycles impossible.

## Source and verification
- engine.js: rules, move generation, immutable capture, exact solver, replay.
- ui.js and index.template.html: offline game.
- build.py: deterministic assembly from seven existing CSV shards.
- test.cjs: independent JS replay of every archived winning path and initial move count; inventory, mirror uniqueness, tier totals, edge cases and sampled solver searches.

The original archive remains unchanged. The difficulty filter describes piece count, not measured human difficulty. No affiliation with the original commercial game.

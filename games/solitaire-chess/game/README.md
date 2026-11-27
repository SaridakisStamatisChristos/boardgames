# Capture Atlas — offline game v1

A self-contained browser game for the **canonical 28,000** Capture Atlas positions. No npm dependencies, web server, account, or internet connection at runtime.

From the repository root (Python 3 and, for tests, Node.js 20+):

```sh
python games/solitaire-chess/game/build.py
node games/solitaire-chess/game/test.cjs
```

Open `games/solitaire-chess/game/dist/capture-atlas.html` in a browser. The generated HTML contains the full catalog, UI and engine; keep the source directory and canonical CSV shards for rebuilding. The separate JSON is for verification and tools. GitHub Actions also packages the standalone HTML and source.

## Play
Click a piece, then a highlighted legal capture. Use undo/redo, restart, exact hints, solve step, card number, piece-count filter, random, next and next unsolved. Progress is stored locally when supported by the browser; it is separated by rule mode. Hints and solve-step mark the current attempt assisted; assisted wins do not count as unassisted clears.

Archive mode preserves a king if present, matching the published solution convention; uncheck it to use basic capture rules (king can be captured). No check, promotion, turns or noncapture moves. A legal but losing move is allowed. The solver searches the current board with memoized depth-first search; each move removes one piece, making cycles impossible.

## Source and verification
- engine.js: rules, move generation, immutable capture, exact solver, replay.
- ui.js and index.template.html: offline game.
- build.py: deterministic assembly from seven existing CSV shards.
- test.cjs: independent JS replay of every archived winning path and initial move count; inventory, mirror uniqueness, tier totals, edge cases and sampled solver searches.

The original archive remains unchanged. The difficulty filter describes piece count, not measured human difficulty. No affiliation with the original commercial game.

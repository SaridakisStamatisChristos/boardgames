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

## Adversarial hardening
- Solver, generator, and analysis run in cancellable local Web Workers; navigation or board changes terminate stale work. Interactive solver search is bounded to 100,000 expanded nonterminal states and a 15-second worker deadline. Budget/timeout reports unknown rather than unsolvable. Browsers blocking blob workers can still play manually.
- Progress uses two fixed-size bitmaps (one per rule mode), each 102,098 hexadecimal characters at full capacity, independent of how many puzzles are cleared. Legacy list progress migrates automatically. Open tabs merge monotonic progress best-effort; localStorage is not a transactional multi-tab database. Storage failures leave the current session playable and display a warning.
- Build checks the original Atlas CSV SHA-256 and the ordered, compact census-board SHA-256. The latter was reproduced by independent local geometry enumeration of 797,328 mirror classes (380,390 winning). It protects stable census IDs against reordered or modified input.
- Geometry regression uses a separate ray-walking oracle, not the engine's target-based implementation. Browser tests include repeated captures, undo/redo, malformed import retention, stale worker callbacks, worker failures and quota errors.
- Cancelled or failed assistance requests conservatively mark the current attempt assisted; restart resets this. Human difficulty calibration and non-Chromium browser testing remain outside this pass.

## Deep assurance pass
The independent property suite tests complete two-piece geometry, arbitrary inventory-valid boards (including unsolvable positions), reflection symmetry, capture conservation, witness legality, and exact sequence counts against a separate coordinate-walking oracle. The targeted mutation campaign contains 28 non-equivalent engine/progress defects and explicitly documents the redundant self-capture guard as an equivalent mutant excluded from that campaign. This is a targeted mutation result, not a whole-codebase mutation or coverage percentage.

Card-number inputs are no longer rewritten by unrelated renders or storage events. Worker response handlers reject malformed messages and invalid first moves; generation requests retain their original piece count. When available, Web Locks serialize same-origin progress read/merge/write operations. Browsers without Web Locks retain best-effort monotonic merging; legacy migration and storage across unrelated file origins are not claimed to be transactional. The browser test suite now covers actual concurrent tabs, narrow viewports, and Chromium, Firefox and WebKit. Offline file storage and blob worker support can differ by browser; manual play remains available and offline hint support is reported explicitly.

Build input record counts are bounded, canonical digests and header checks remain mandatory, and generated outputs are staged before replacement, with HTML published last. Individual replacements are atomic, not a multi-file transaction. Failed validation preserves the previously generated playable HTML. Source artifacts now include the archive verification/enumeration scripts as well as game code and data.

## Recovery assurance follow-up
Worker solutions and generator witnesses must replay completely to a valid terminal position before any move or generated puzzle is accepted. Analysis replies are checked for bounded state counts, legal-first counts and internally consistent result fields; these checks are not a second exhaustive analysis. Failed progress saves remain dirty and retry when the puzzle is cleared again; stale subset snapshots are reconciled, including in browsers without Web Locks. Completed unassisted attempts retain that status when analyzed afterwards. The recovery tests inject worker failures, stale responses, invalid witnesses, storage quota failures, repeated/obsolete storage events and history branching. The additional UI mutation campaign targets ten non-equivalent recovery/state-transition defects. The original 28 engine/progress mutants remain separate. This does not constitute a whole-codebase mutation score.

Census generation now stages and validates the compressed cache before publishing it; interrupted or falsely successful enumeration cannot leave a bad final cache. Existing invalid externally supplied or cached files are still rejected, not silently deleted. Tests simulate both nonzero and zero exit with corrupt output.

## Search fast paths and portable progress
The public rules API still validates board inventory and coordinates. Recursive search starts from a validated board and uses only moves returned by internal legal-capture enumeration: each successor removes one piece without creating an inventory violation. Immutable precomputed geometry stores reachable targets and intervening squares for each piece/source/target, preserving ascending target order and the original deterministic solution selection. Occupancy and king-preservation checks remain active on every capture. Sequence counts and floating-point random-play probability share one memoized traversal.

Use **Export progress** to download a local JSON backup of both rulesets, including unsaved clears retained in the current session. **Import progress** validates the complete backup before merging either bitmap and never subtracts clears. The version and canonical catalog fingerprints identify the exact puzzle ordering; incompatible, malformed, oversized or noncanonical padding data is rejected. Backups work across the full and Atlas-only editions and browser/file origins. They contain clear flags, not current board history or custom layouts. The fingerprints identify the catalog; they are not a cryptographic signature of player progress. Storage failures remain visible; export can preserve session progress even if localStorage is unavailable.

CI includes portable backup roundtrips and real download/import tests across Chromium, Firefox and WebKit. Core coverage minimums are 95% lines, branches and functions; these do not cover the whole UI. The benchmark evidence for fast paths is preliminary and not a universal performance guarantee.

## Default packed bitboard backend
The standard build now embeds the verified packed-bitboard moves, solve and analysis adapter. Board validation, capture application, replay and puzzle generation retain the reference implementation. The underlying reference engine remains available via `python games/solitaire-chess/game/build.py --reference` (use a separate `--output` directory to keep both HTML files). The legacy `--bitboard` flag is still accepted; combining it with `--reference` is rejected. This is an explicit build-time fallback, not automatic retry after a worker failure.

The bitboard assurance workflow enforces 95% minimum line, branch and function coverage on bitboard.cjs separately, exhaustive four-piece differential checks, full-catalog comparisons, targeted mutations and the benchmark. The regular game workflow tests the default bitboard HTML; the assurance workflow tests the reference HTML in Chromium, Firefox and WebKit. Both workflows retain the canonical data and backup format. See experimental/README.md for benchmark provenance and algorithm details.

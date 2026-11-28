# Knight Moves Ultra v3.0.21 — pass preview confirmation

Base: complete v3.0.20 Mutation-Resolution source archive (2,025 entries), including the historical mutation campaigns and their evidence. This release does not change the move engine, native C++/WASM, models, or game rules.

## Changes

- `ui.js`: clicking the provisional sphere at the end of a route containing at least two squares commits that pass; clicking another legal highlighted receiver extends the route. The existing Finish pass and automatic terminal/no-further-receiver completion remain available. Improved pending-pass status, accessible square label and finish-button label.
- `template.html`: updated instructions and visible version.
- `package.json` and `README.md`: updated release metadata and controls.
- `test_v3021_browser.py`: real browser regression exercising consecutive turns, both geometries, route extension, undo, cancellation and button confirmation.
- Two older browser assertions updated to the new route-conflict message; their remaining checks are unchanged.
- `KnightMoves.html`: generated from the source with `node build.js`; byte-for-byte identical to the previously delivered v3.0.21 HTML.

## Verification in this packaging run

- Node.js 22.16.0 build: PASS.
- Comparison against the delivered v3.0.21 standalone HTML: identical.
- `python test_v3021_browser.py`: PASS.
- `python test_campaign15_browser.py`: PASS.
- `python test_adversarial_browser.py`: PASS.
- Browser tests use Chromium and offline HTML with simulated local storage in this sandbox; direct file navigation is blocked by sandbox browser policy. The initial file-navigation attempt was replaced by the established set_content harness.

The full historical test, mutation and benchmark campaigns were not rerun for this UI-only packaging change. Historical evidence remains explicitly historical. The user's permanent lock after a committed turn was not reproduced in the prior diagnosis; the confirmed repair addresses uncommitted pass previews.

## Rebuild

Node.js 22+: `npm run build` (no npm dependencies). Open `KnightMoves.html`. See README.md for native rebuilding, research scripts and test requirements. To run the new browser regression, install Python Playwright and Chromium, and run `python test_v3021_browser.py`. Set `CHROMIUM_PATH` if required.

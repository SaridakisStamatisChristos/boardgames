# Knight Moves Ultra v3.0.23 — universal movement and route animation

## Implementation
- Removed manual route checkbox, Finish pass button, preview/extension logic and corresponding keyboard shortcut. The only movement flow is select a piece, select any highlighted legal destination. Both block and sphere choices use `E.legal` for the same selected origin. Existing shortest-path engine logic is unchanged.
- Position, move history, persistence and turn commit synchronously once; the visual route never controls legality. The sphere animates through every intermediate receiver, and block moves animate between their endpoints. AI search starts once the animation completes, normally 140 ms per leg. The next hotseat player can move immediately; rapid play interrupts stale animation rather than blocking input. Reduced-motion mode skips animation.
- Undo, restart, review, import, board rotation, resize and scroll remove stale animation. A bounded fallback timer and animation error handling prevent a visual fault from stalling AI scheduling. Input is not intercepted by the animation overlay.
- Preserved underlying JS engine, C++/WASM, learned models, opening book and historical evidence. Old manual-mode-specific test assertions were replaced with the approved universal behavior; original versions of modified tests are kept in `evidence/movement23/historical-tests/`. Legacy browser tests use reduced motion to isolate their logical/fault assertions; separate animation tests run with motion enabled.

## Executed tests
- Node core: 53 passed, no failures.
- Existing browser suites: 17/17 passed; statuses in `evidence/movement23/browser/`.
- Independent rules oracle: 355 seeded moves (197 sphere passes, 137 of those indirect; 158 block moves), 32 alternating direct passes, both colors/geometries, legal highlights, state/history/persistence, terminal wins/draws, undo/review and native handoff after import. Zero page errors.
- AI handoff: 18 real human sphere-to-AI replies across nine engines and both geometries, keyboard and mobile touch emulation.
- Dedicated Chromium animation: exact route keyframes for an indirect pass, direct and block animations, rapid consecutive moves and repeated clicks, cleanup on lifecycle events, injected animation failure, reduced-motion bypass; zero page errors.
- Standalone build succeeds from source. All original archive files remain present; historical source and evidence remain intact. Screenshot previews were refreshed by browser tests.

## Scope and limitations
Full historical npm test, mutation, training, performance and native recompilation campaigns were not rerun. A longer parallel run was interrupted; the two affected movement/handoff suites were rerun individually to completion. The partial initial logs are not release gates. Chromium only; mobile is emulated, and the historical browser suite falls back from unavailable direct file navigation to injected HTML. The animation test verifies keyframes and cleanup, not subjective visual quality. Resize, scroll and rapid next moves may interrupt an animation intentionally; no game state is lost. No claim of exhaustive verification of every possible board position.

## Reproduction
`npm run build`

`node --test test_engine.js test_compat.js test_forge.js test_adversarial.js`

`npm run test:movement` (Python Playwright + Chromium required)

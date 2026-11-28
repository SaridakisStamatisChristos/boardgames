# Four-survivor equivalence audit — one formal pass

## Immutable basis

Production source: merged Quixo PR #21, head `64ad2cffd15e25e81a5f06afbf7cad5a28f6cd07`, verified [CI 46180433755](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46180433755). This successor starts at main `cc1879477b361d7cc8985ed33afff8770bb9717a`; the 15 source bindings in `ui_survivor_model.js` pin the identical Git blobs. The frozen raw mutation inventory is still 835 detected / 844, nine survivors. No mutation runner, baseline, production source, standalone bundle, threshold, or old evidence is edited.

## Claim and observation boundary

The equivalence claim concerns supported user actions, valid engine and puzzle contracts, native browser behavior, and observable game/controller state at synchronous event boundaries. Arbitrary external scripts, reentrant monkey-patched DOM/engine functions, resource exhaustion, intermediate attribute mutation records and timing/instruction counts are not part of this claim. Browser replay independently tests selected actual observations; it is not exhaustive. A source change invalidates this review until the model-to-source correspondence is reviewed again.

## Inductive proof obligations

### app-70 (initial animation flag)

The top-level initializer sets animating, then defines handlers, invokes populate(0) -> renderAcademy and registers remaining handlers, then synchronously calls reset. The pre-reset Academy path reads puzzle selection, mode and progress but never animating. reset -> cancelSearch calls visual.stop without notification (visual controller starts with no current job), sets animating=false, then render and schedule read it. JavaScript run-to-completion prevents asynchronous callbacks before this write; a native DOM mutation observer runs at a microtask checkpoint, not between these synchronous statements. Thus the original and mutant first-read value agree. This is a dataflow/dominance proof under normal initialization, not a proof of arbitrary exceptional or reentrant execution.

### app-78 (post-defender horizon)

Induction invariant: an attacker-to-move state has odd positive left; every attack decrements left, and only a nonterminal attack leaving positive even left installs the defender callback. A defender reply decrements once more to a positive odd integer. Unknown or absent replies never execute the changed guard. Every history entry contains the pre-move role and horizon; undo cancels animation ownership, pops back to an attacker snapshot, and restores left. reset installs a fresh catalog horizon (1, 3 or 5). Animation stop clears current ownership before invoking done; both timer and promise handlers check object identity, and stop(false) cancels without notification. An immediate completion is the composition of attack and finish with no external interleaving. Navigation and preview changes cannot modify the horizon; resize and animation speed changes notify only the current job. Terminal branches may stop at zero after an attack but never install the defender callback. Consequently left<=0 and left<0 agree at the changed guard in every reachable modeled state. The model overapproximates terminal/disproven/unknown and reply outcomes, and checks all event transitions to closure, not just a bounded trace depth.

### studio-ui-209 (arrow-disabled predicate)

Induction invariant edit implies selected===null. Initialization, toggle, load, clear, import, paint, turn change, back and successful play all preserve it: play explicitly sets edit=false and selected=null; selection changes only in the non-edit cube handler. A failed operation does not create an edit selection. Rank-play follows the same play transition; worker completion, cancel and navigation do not change selection. The valid rules engine returns integer move sources and no moves on terminal boards. Thus if edit or winner is true, the matching-move predicate is false. If both are false, both original and mutant reduce to !match. This proves equality of the arrow disabled value. The mutant may execute an extra bounded array scan; cost equality is not claimed.

### studio-ui-10 (nested navigation)

The inner Studio exit handler writes gameView.hidden=false (mutant true), then the outer Game handler synchronously writes false, or the Tournament handler writes true. All supported transitions among Game/Studio/Tournament agree on final hidden flags in the abstract model. But a stronger observation contract is refuted: Studio -> Game has model write traces [(true,false),(false,false)] and [(true,true),(true,false)]. Intermediate attribute mutation records can expose the difference, despite identical final view flags. The browser audit attaches a real MutationObserver and requires a distinguishing trace while separately checking event-boundary visibility, navigation aria state and focus. This is a counterexample to strong equivalence, not a legitimate new mutation kill under the original gameplay contract. Keep this survivor explicitly observation-dependent.

## Executable evidence

The exact model function was executed in the authoring JS runtime before commit: startup reads [false,false]; puzzle product closure 52 state pairs, 988 event transitions, 24 combined guard visits; Studio product closure 54 state pairs, 2106 event transitions, 316 combined predicate checks; nine navigation pairs, a write-trace witness. Both reachable-state invariants are checked at every visited pair, with explicit boundary counterexamples when assumptions are dropped. These finite abstract results depend on the manual source correspondence above; they are not machine-verified semantics of all JavaScript or all possible browser traces.

Run inside Quixo-Ultra with pinned Node 22.16.0, TypeScript 5.8.3, Python 3.13 and Playwright 1.57.0:

```sh
node ui_survivor_model.js
python ui_survivor_browser.py
```

The browser script regenerates the full manifest to identify exactly four source spans, checks all bindings, replaces precisely one UTF-16 source span in a temporary in-memory copy of the exact standalone HTML, and compares original/mutant in separate native Chromium contexts. It tests initialization, actual legal puzzle moves including live animation cancel/forced-completion paths, Studio edit/explore/back/terminal states, and navigation with a real MutationObserver. No modified game is distributed. It is an independent additive CI gate; it does not rewrite the 99-case protocol test or the 844-case mutation inventory. Browser outcomes remain pending until this successor CI runs.

## Disposition

Do not publish an adjusted 100% whole-program score. Three candidates have inductive/dataflow proofs of their scoped properties plus finite model evidence; navigation has a scoped final-view equivalence argument and a strong-observation counterexample. Five earlier domain-restricted predicate proofs remain separate. Raw historical score stays 835/844 (98.93%). All nine are retained in the source-bound ledger.

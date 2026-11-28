# KnightMoves Ultra v3.1.0 — Engine consolidation

## Scope and disposition
Recovered the interrupted workspace and completed a bounded consolidation. Native exact search remains recommended. The new certified profile is explicitly experimental. No underlying rules, native WASM, neural weights, or prior evidence were changed. The browser build embeds the existing deep board table and certificate checker; it selects a certified winning move only if the rank proof is valid and the actual history does not invalidate it, otherwise delegates to native search. Loss, draw and unknown positions never override native search. Rank is an upper bound on the forced win length. No full-game solution is claimed.

## Championship evidence
Four profiles, four color-swapped opening pairs per matchup, 12 ms nominal time per move, depth ceiling 8. 48 completed games, 2,356 legal moves, 2,164 engine decisions. Strategic 16–8, certified 15–9, native 11–13, NNUE 6–18. Certified vs native 7–1. All games resolved and no flagged overruns. No certified hits occurred. The timed outcomes are not deterministic and cannot be attributed to certified guidance.

Independent 16-pair certified/native duel with 1,147 prior canonical opening reservations excluded, nominal 16 ms, depth ceiling 8. Certified 13–19, score 40.625%, paired sign p=0.96875, 1 positive/4 negative/11 tied pairs, no caps or flagged overruns. 32 games, 1,277 moves, 1,149 engine decisions. Zero certified hits. No promotion. Neither a positive nor a negative general tablebase strength claim follows; the test exposed a coverage gap. No global rating ranking established.

Both runs resumed from pair checkpoints and were verified by the JS runner; independent Python rules replay accepted all 80 games and 3,633 moves. Raw manifests, paired game records and summaries are included. Archived JS verification pins host identity and source hashes; portable Python replay verifies game legality and outcome, not timing or search provenance.

## Targeted verification
- Five new JS test groups passed; all 3,440 nonterminal win certificates returned a legal lower-ranked losing successor both with and without fresh history (6,880 lookups). In 64 archived queries, 30 certified wins were usable with actual history. The repeated loss-to-draw fixture and unknown positions fall back to native.
- 59 focused existing engine, compatibility, tournament and tablebase tests passed.
- Chromium confirmed a certified worker move with real replay history, native fallback on an opening, default native and no page errors. Movement and animation regression passed.
- Package includes the complete source and historical reports. No full historical mutation rerun or new project-wide coverage claim. The first table certification took about 156 ms in Node; cold initialization overhead and embedded table size remain costs. The playable HTML grows to about 1 MB. Timed championship pre-initializes the certified table outside per-decision timing; the UI first hit pays this cost. The native fallback accounts for lookup time and is not guaranteed to match timed native traces. The new tournament runner has not undergone the full older mutation campaign.

## Next
Improve coverage by collecting independent endgame roots from real games, symmetry-aware proof reuse, and targeted history-aware solving. Evaluate on endgame-stratified and ordinary held-out starts separately before promoting. Full mathematical solution v4 remains open.

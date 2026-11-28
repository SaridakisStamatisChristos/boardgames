# KnightMoves v4 research milestone 01: symmetry quotient

The v3.1.0 playable release and its selected engine remain untouched. This is an additive research module, not a claim that the initial position is solved.

## Semantics

Board-only retrograde: goal/no legal moves terminate; infinite play is draw. A bounded open graph is **not** sufficient to classify unresolved nodes as draws. Exact history proofs: goal/no moves before threefold repetition, using the existing v3.0.29 proof contract.

Four transformations preserve legal move endpoints and side-to-move outcome: identity, horizontal reflection, vertical reflection with color exchange, and their composition. Every map is an involution. Horizontal reflection preserves goal ranks; vertical reflection reverses goal ranks and must exchange the colors and turn. Both preserve knight offsets, line obstruction, and terminal goal-pass endpoints. Thus the group acts by graph automorphisms. Canonicalization fixes side to move and then chooses the lexicographically minimal horizontal orientation. Symmetric positions can have fewer than four distinct images.

Retrograde operates on unique child orbits. A winning state has a losing child of lower rank; a losing state requires every child orbit to be winning at lower rank. Missing successors keep the universal obligation open. Only a genuinely closed graph permits classifying the residual graph as drawn. Each quotient proof is expanded into ordinary positions and passed to the existing independent Python verifier; no proof checker must trust the symmetry implementation. Proof ranks are upper bounds, not asserted shortest distances.

**History warning:** canonicalizing each historical board independently is unsound. A legal repetition concerns the exact board, not an orbit. The entire validated history and all certificate moves are transformed with one fixed group element, then the certificate is transported back to the original orientation and checked. The history proof search still uses the existing bounded minimax implementation; no performance gain from history symmetry is asserted.

## Reproduction

```sh
node --test test_quotient40.js
node campaign40.js /tmp/knightmoves40
```

The dedicated CI workflow replays expanded tables and eight transformed repetition proofs using the independent Python rules implementation. The campaign uses orbit-closed roots, both passing geometries, identical depth and a generous state cap. Wall-clock measurements are descriptive single runs, not a speedup claim. The first milestone does not include global tablebases, compressed disk storage, proof-number search, or an opening solution. Next: larger disjoint root campaigns, packed state identities, external-memory frontier and checkpointing, followed by history-aware proof-number search.

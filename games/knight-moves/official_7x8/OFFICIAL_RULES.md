# Knight Moves — official rules and illustrated instruction sheet

**Game:** *Knight Moves™* (Donald Green; © 2005), Family Games America FGA Inc.  
**Version represented:** 7 columns × 8 ranks, ten wooden blocks (five per player), two metal spheres (one per player).  
**Primary evidence:** photograph of the manufacturer’s one-page instruction sheet supplied by the board owner, 12 November 2026.  
**Manufacturer PDF:** https://familygamesamerica.com/mainsite/web_cache/FGA/BOARD_GAMES/consumerPDF/3-164804287379.pdf

## Manufacturer's illustrated rules

![Photograph of the manufacturer's original Knight Moves rules with setup and Figures 1–4](assets/knight_moves_instruction_sheet.png)

The linked image is a legibility-optimized copy of the owner-supplied manufacturer's sheet. Refer to the image for the original Figure 1 setup and the manufacturer's diagrams. The sections below are a faithful functional restatement for rule-engine implementation, not a replacement for the manufacturer’s original publication.

## Objective

Be the first player to deliver **your metal sphere** to **any square on the opponent's home edge** of the board.

## Setup — Figure 1

The board is **7 squares across** (files a–g) and **8 squares tall** (ranks 1–8). Five wooden blocks belong to each player, and each player starts with one metal sphere resting on their centre block. Players choose which colour each controls and decide who goes first.

With **White** at rank 1 and **Black** at rank 8, the photographed starting formation is:

- White blocks: **b1, c1, d1, e1, f1**, sphere **d1**.
- Black blocks: **b8, c8, d8, e8, f8**, sphere **d8**.
- White wins upon reaching rank 8; Black wins upon reaching rank 1.

```text
      a b c d e f g
  8   . b b B b b .    B = Black block carrying sphere
  7   . . . . . . .    b = other Black block
  6   . . . . . . .    W = White block carrying sphere
  5   . . . . . . .    w = other White block
  4   . . . . . . .
  3   . . . . . . .
  2   . . . . . . .
  1   . w w W w w .
```

## On your turn, choose exactly one of two actions

### 1. Move one unoccupied block (Figure 2)

Move exactly one **own block that is not carrying its sphere** to an unoccupied square by a **chess-knight displacement**: two squares along one coordinate, one along the perpendicular coordinate. Knight jumps may travel over other blocks and spheres: only the **destination** must be empty. Moves may go in any allowed direction, including backward. A block carrying its sphere may **never move** while occupied.

### 2. Pass your sphere (Figure 3)

Pass your own sphere to another of **your own** blocks along a **direct, unobstructed straight line**. A turn may contain multiple consecutive passes from own block to own block; the sphere may not **land on the same block more than once in that turn**. These linked passes constitute **one turn**. The sphere may travel in any direction, including backward.

**Important obstruction rule (Figure 4):** a sphere may **not pass over an opposing wooden block**, whether or not that opposing block is carrying its sphere. The manufacturer states this specifically for *opposing* blocks. Passing above a friendly block without landing is not prohibited in the sheet.

**Geometric model in current Python / corrected C++ software:** any direction means a straight segment connecting the centres of two of your blocks, with a pass obstructed when the centre of any opposing block lies strictly between the two endpoints. The corrected C++ engine additionally exposes a `--geometry queen` comparison mode limited to horizontal, vertical and diagonal lines. The manufacturer's text says "any direction" but does not exhaustively formalize which off-axis slopes are permissible; this is an implementation interpretation rather than a claim of a fully specified geometry.

## Winning

The **first player whose own metal sphere reaches any square on the opposite edge** wins immediately. A winning pass stops the game; no further move by either player is permitted.

## Rules not specified on the printed sheet

The photographed manual does not specify whether repetition constitutes a draw, how to adjudicate a no-legal-move position, or any move-count limit. The solver must declare assumptions before reporting full-game win/draw/loss results. In particular, the C++ AI's repetition-as-draw shortcut is a **model convention**, not a documented manufacturer rule.

## Implementation crosswalk

| Rule | Engine consequence |
|---|---|
| 7 × 8 squares | Exactly 56 possible block locations |
| 5 blocks and 1 sphere per player | Exactly ten disjoint blocks; each sphere sits on its owner's block |
| Block carrying sphere cannot move | Remove the carrier from knight-move candidates |
| Knight jump ends on empty square | Destination must not be occupied; intervening occupancy irrelevant |
| Sphere passes to own blocks | Sphere destinations are the currently placed same-colour blocks |
| Multiple sphere passes in one turn | Return the reachable final sphere destinations; a route must not revisit a landing |
| Opposing blocks obstruct sphere line | Only opponent positions are line-of-sight blockers |
| Opposite edge is goal | Terminal state immediately after winning pass |
| Repetition/no-move not defined | Avoid unconditional global solved-game claims |

## Provenance and scope

The photograph in `assets/knight_moves_instruction_sheet.png` reproduces the owner-provided sheet for study and verification. Text and diagrams remain attributable to Family Games America / Donald Green. This archive is unofficial and not endorsed by the publisher. [Current verified C++ solver and play engine](claude_cpp_km007/README.md); [current official Python engine](README.md); [historical research checkpoint](CHECKPOINT.md).

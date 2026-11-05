# Solitaire Chess — Capture Atlas Archive

An unofficial independent challenge archive for the 4×4 **ThinkFun Solitaire Chess** capture puzzle. Game creator: Vesa Timonen. Not affiliated with ThinkFun or Ravensburger.

## Archived puzzle editions

| Edition | Challenges | GitHub materials |
|---|---:|---|
| Capture Lab | 240 | [Puzzle manuscript and answer key](data/capture-lab-240/) |
| Capture Atlas v2 | 2,800 | [Complete CSV catalog, solution key, legacy card crosswalk](data/capture-atlas-2800/) |
| Capture Atlas v3 | 28,000 | [Full seven-part CSV catalog](data/capture-atlas-28000/) |
| Four-piece census | 380,390 winning positions | Original compressed research archive inventoried separately; binary pending GitHub transfer |

The 28,000-card catalog includes the preceding 2,800 layouts and **25,200 additional puzzles**. The seven source shards each contain 4,000 records. Merge them in numeric order, retaining only the first CSV header. Puzzles preserve their original IDs, `CA-0001` through `CA-28000`, and their winning capture sequences.

## Rules and inventory

Board: 4×4. Inventory: king ×1, queen ×1, rook ×2, bishop ×2, knight ×2, pawn ×2. All moves must capture a piece. Pawns capture diagonally toward rank 4; no promotion or check requirements. When a king appears, the supplied winning path preserves it as a **design convention**, not a new game rule.

[Manufacturer instructions](https://www.thinkfun.com/wp-content/uploads/2019/03/BFRefresh-SolChess-83402-Instructions.pdf).

## Scientific status

- All 28,000 printed starting boards were checked to have at least one winning capture sequence and are distinct up to horizontal mirror, with piece quantities no greater than the physical inventory.
- Each printed solution was replay-checked. More than one winning solution may exist.
- The tier labels primarily reflect piece count, **not** independently calibrated human puzzle difficulty.
- The four-piece census of **380,390 winning mirror-distinct layouts** is exhaustive under the king-preserving convention; five through ten pieces were not exhaustively enumerated.
- Across four to ten pieces, the inventory-constrained total is 6,684,306,720 raw arrangements, or 3,342,155,040 up to horizontal reflection. These are **not counts of solvable arrangements**.
- No claim is made that the generated cards do not incidentally overlap official cards.

## Distribution status

The machine-readable text archives are committed here. Previously generated large **PDF and ZIP binaries have not been pushed to GitHub** using this connector. Their original filenames and available checksums are recorded in [DISTRIBUTION.md](DISTRIBUTION.md). The ChatGPT conversation contains downloadable copies. Do not mistake indexed/distributed files for committed GitHub blobs.

## Folders

- [data/capture-lab-240](data/capture-lab-240) — initial book manuscript and solutions
- [data/capture-atlas-2800](data/capture-atlas-2800) — legacy 2,800 puzzle data
- [data/capture-atlas-28000](data/capture-atlas-28000) — complete v3 catalog, sharded
- [source](source/) — verification and publication helpers

**Preservation intent:** Keep source puzzle records and algorithms in Git before storing duplicate multi-gigabyte renderings. Large print-ready releases may be stored as GitHub Release assets or Git LFS later; a Release asset does not change the scientific status of its puzzles.

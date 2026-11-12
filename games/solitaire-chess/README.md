# Solitaire Chess — Capture Atlas Archive

An unofficial independent challenge archive for the 4×4 **ThinkFun Solitaire Chess** capture puzzle. Game creator: Vesa Timonen. Not affiliated with ThinkFun or Ravensburger.

**Original-file recovery (2026-11-12):** The byte-exact Capture Lab 240 original ZIP and three standalone PDFs are now committed in [`originals/`](originals/), with SHA-256 checks and a [recovery ledger](ORIGINAL_BINARY_RECOVERY_2026-11-12.md). Original large Capture Atlas v2/v3 binaries remain unrecovered; their puzzles and solutions are retained as data and regenerated release PDFs.

**Canonical full-collection ZIP now published (2026-11-12):** [Download the entire verified 28,000-puzzle preservation package](https://github.com/SaridakisStamatisChristos/boardgames/releases/tag/capture-atlas-28000-preservation-20261112) — 64,223,532 bytes, containing all seven source shards, original-match CSV, 20 published distribution assets, complete book and solutions, validation code and SHA-256 manifests. The published PDFs are reconstructed, not exact copies of the original 2026-11-05 files.

**Canonical complete edition (2026-11-12):** [28,000-puzzle preservation checkpoint](CANONICAL_28000_PRESERVATION.md) — independently replay-checked 28,000 puzzles and 168,000 winning captures, with seven source shard identities, 20 published assets and original-file exceptions. The 240-puzzle edition is an earlier subset, not the final collection.

**Complete PDF books now stored directly in this repository:** [28,000-puzzle illustrated book](books/Capture_Atlas_all_Puzzle_Book.pdf), [28,000 printable cards](books/Capture_Atlas_all_Cards_A4.pdf), and [complete solutions](books/Capture_Atlas_all_Solutions.pdf). All three PDF files were imported unchanged from the verified v3 GitHub release and checked against their published SHA-256 digests. See [books/README.md](books/README.md) for file sizes and checksums.

## Archived puzzle editions

| Edition | Challenges | GitHub materials |
|---|---:|---|
| Capture Lab | 240 | [Puzzle manuscript and answer key](data/capture-lab-240/) |
| Capture Atlas v2 | 2,800 | [Complete CSV catalog, solution key, legacy card crosswalk](data/capture-atlas-2800/) |
| Capture Atlas v3 | 28,000 | [Full seven-part CSV catalog](data/capture-atlas-28000/) |
| Four-piece census | 380,390 winning positions | [Complete compressed census (Release asset)](https://github.com/SaridakisStamatisChristos/boardgames/releases/download/capture-atlas-28000-v3/all_380390_solvable_four_piece_positions.csv.gz) — regenerated and published |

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

## Download the GitHub edition

**[Capture Atlas v3 — 20 downloadable release assets](https://github.com/SaridakisStamatisChristos/boardgames/releases/tag/capture-atlas-28000-v3)**. The release contains the complete 28,000-card deck, puzzle book, answer key, all seven individual 4–10-piece decks and solutions, the full puzzle CSV, and the exhaustive 380,390-position four-piece archive. The census asset is a freshly regenerated compressed file (SHA-256 `40431a803c4fd10aae8a4568a36b533a7891c44b8301b03c443b86a59e98c75b`, 3,659,074 bytes), **not** a byte-for-byte copy of the original conversation's archive.

A [successful verification-and-build workflow](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42032236673) independently replayed every capture sequence and re-enumerated the four-piece universe. The full catalog is **byte-for-byte identical** to the original catalog (SHA-256 verified). These GitHub PDF files were freshly rendered from the archived positions; they are **not bitwise copies** of the original ChatGPT PDFs. Original large PDF/ZIP binary checksums and untransferred originals are documented in [DISTRIBUTION.md](DISTRIBUTION.md).

## Folders

- [data/capture-lab-240](data/capture-lab-240) — initial book manuscript and solutions
- [data/capture-atlas-2800](data/capture-atlas-2800) — legacy 2,800 puzzle data
- [data/capture-atlas-28000](data/capture-atlas-28000) — complete v3 catalog, sharded
- [source](source/) — verification and publication helpers

**Preservation intent:** Keep source puzzle records and algorithms in Git before storing duplicate multi-gigabyte renderings. Large print-ready releases may be stored as GitHub Release assets or Git LFS later; a Release asset does not change the scientific status of its puzzles.

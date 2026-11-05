# Capture Atlas 28,000 — Full Data Archive

Seven ordered CSV shards, **4,000 puzzles per file**, covering every card in the 28,000-puzzle encyclopedia. The first 2,800 cards retain their original IDs and solutions.

```
catalog-part-01.csv: CA-0001 through CA-04000
catalog-part-02.csv: CA-04001 through CA-08000
catalog-part-03.csv: CA-08001 through CA-12000
catalog-part-04.csv: CA-12001 through CA-16000
catalog-part-05.csv: CA-16001 through CA-20000
catalog-part-06.csv: CA-20001 through CA-24000
catalog-part-07.csv: CA-24001 through CA-28000
```

Rows carry the card ID, piece count, 4×4 board layout from rank 4 downward, inventory, number of legal first captures, a complete winning capture sequence, final piece and final square.

To validate and merge all seven files from the repository root:

```bash
python games/solitaire-chess/source/verify_archive.py \
  --output games/solitaire-chess/dist/catalog_all_28000.csv
```

To produce printable PDFs (requires `pip install reportlab==4.2.5`):

```bash
cd games/solitaire-chess
python source/render_printables.py --output dist
```

To recreate the complete four-piece census:

```bash
cd games/solitaire-chess
python source/exhaustive_four_piece.py \
  --output dist/all_380390_solvable_four_piece_positions.csv.gz
```

**Evidence:** All 28,000 source positions and winning move lines were checked by the independent solver. The four-piece count is exhaustive only when king preservation is imposed when the king appears. Other piece counts are a selected subset, not a complete census.

For original binary checksums and the distinction between original and regenerated PDF layouts, see [../../DISTRIBUTION.md](../../DISTRIBUTION.md).

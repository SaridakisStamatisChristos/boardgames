# Solitaire Chess — original-binary recovery checkpoint (2026-11-12)

## Recovery and verification
The following four original 2026-11-05 assets were recovered from the owner's ChatGPT Library and independently verified against the SHA-256 digests recorded in `DISTRIBUTION.md`. Exact Git blob SHA-1 values were also verified against the bytes now committed here.

| Original filename | Size in bytes | SHA-256 | Git blob SHA-1 |
|---|---:|---|---|
| [Capture_Lab_240_Complete_Collection.zip](originals/Capture_Lab_240_Complete_Collection.zip) | 797354 | `5793f4d8d4d65ffceaf91cc5c00132ae90f535845cec8e3a7c4d62d4c6267b95` | `17abbc14d4054066dcc24751673380b658c8a102` |
| [Capture_Lab_240_Puzzle_Book.pdf](originals/Capture_Lab_240_Puzzle_Book.pdf) | 535989 | `8f0bda8354cf34dfedd39f470df48d9d4732be9f3b083e42a6ea58f5e8c8c5c0` | `fc0b1a430b6f35e9449cf01ccf109c0c77b65160` |
| [Capture_Lab_240_Cutout_Cards_A4.pdf](originals/Capture_Lab_240_Cutout_Cards_A4.pdf) | 378899 | `f051bcdf1036bba67580eed242564da9a966691dd89f78c0fe20946d9ff44574` | `991e2f516d09723513ef17c22be6ec7dc334e047` |
| [Capture_Lab_240_Answer_Key.pdf](originals/Capture_Lab_240_Answer_Key.pdf) | 122538 | `b89752a23a107e4130eda892140d2c3e22b584e8d3d8369b74871d903af1eaca` | `b134dcd61bede787460c6934e2686c7d8e7e35b8` |

The ZIP was tested successfully with ZIP CRC validation and contains original source code, JSON, catalog, Markdown and its own internal PDF outputs. **Its three internal PDFs have different byte sizes/hashes from the three separately recovered PDFs**, even though the ZIP and standalone PDFs are all exact matches to their respective originally recorded hashes. Preserve both.

## Full Capture Atlas v3 preservation
The complete 28,000 original puzzle IDs, start boards and winning capture sequences are saved as seven CSV shards under `data/capture-atlas-28000/`, and 20 reproducibly regenerated downloads are available in [Release v3](https://github.com/SaridakisStamatisChristos/boardgames/releases/tag/capture-atlas-28000-v3). The original full catalog CSV is byte-identical according to the distribution ledger.

**Unrecovered original binaries:**
- `Capture_Atlas_2800_Complete_Collection.zip`
- `Capture_Atlas_28000_Complete_Archive.zip`
- `Capture_Atlas_28000_Essential_Collection.zip`
- `Capture_Atlas_25200_New_Additions.zip`
- `Capture_Atlas_28000_Full_Encyclopedia.pdf`
- `Capture_Atlas_28000_All_Cutout_Cards_A4.pdf`
- `Capture_Atlas_28000_All_Answers.pdf`
- `Capture_Atlas_2800_Full_Encyclopedia.pdf`
- `Capture_Atlas_2800_All_Cutout_Cards_A4.pdf`
- `Capture_Atlas_2800_All_Solutions.pdf`
- `puzzles_all_28000.json`
- `original all_380390_solvable_four_piece_positions.csv.gz`

These filenames are outstanding only as *byte-exact original packages*; regenerated PDF editions do exist and preserve puzzle content but may differ in layout, metadata and additional original JSON fields.

## Archival policy
Do not substitute a regenerated PDF, ZIP or compressed census for an original byte-exact file. When a candidate original is recovered, compute SHA-256, compare to `DISTRIBUTION.md`, and archive without modification. Large files should be distributed as release assets rather than normal Git blobs. This checkpoint changes no existing puzzle data or reconstructed release.

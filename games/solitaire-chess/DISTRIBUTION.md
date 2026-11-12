# Capture Atlas — Distribution and Integrity Ledger

**Status (2026-11-12):** GitHub Actions published 20 reproducibly regenerated release assets for the full 28,000-puzzle set. The combined 28,000-row CSV matches the original SHA-256 exactly (`3ec49f8e53dbefd60bb3d8090546c42c05f06ee30f7715f83bbd165bcd585a85`). On 2026-11-12, the four **original 240-puzzle** deliverables (one ZIP and three standalone PDFs) were also recovered from ChatGPT Library, checked against their recorded SHA-256 values and committed byte-for-byte in [`originals/`](originals/). See [`ORIGINAL_BINARY_RECOVERY_2026-11-12.md`](ORIGINAL_BINARY_RECOVERY_2026-11-12.md). Original 2,800- and 28,000-puzzle ZIP/PDF/JSON packages are still not present byte-for-byte on GitHub.

## Checkpoint of original files produced on 2026-11-05

| Original deliverable | Bytes | SHA-256 |
|---|---:|---|
| Capture_Lab_240_Complete_Collection.zip | 797,000 approx. | `5793f4d8d4d65ffceaf91cc5c00132ae90f535845cec8e3a7c4d62d4c6267b95` |
| Capture_Atlas_2800_Complete_Collection.zip | 16 MB approx. | `bf23055fa16047a78017da3303531ab3dcaf3dfff6aabf0b3e03ce8749002d0d` |
| Capture_Atlas_28000_Complete_Archive.zip | 213 MB approx. | `f6c84c85eb59a0ac2ea729306e19cabc9bebb26369baeef04e28f17561a87719` |
| Capture_Atlas_28000_Essential_Collection.zip | 114 MB approx. | `ab3d7c04fb114f51d4fb3b748e6d9ca15be35f67c3bc326c8e30d53d6dfecc4b` |
| Capture_Atlas_25200_New_Additions.zip | 100 MB approx. | `df27fb0a63a783ad40ee5588da53e609826683194a04a554edb2df1108a81e60` |
| Capture_Atlas_28000_Full_Encyclopedia.pdf | 44,644,301 | `c9492a25901cf2fc49a220b1a0f459c377e090e182749635b3fd8cbf9534c5fa` |
| Capture_Atlas_28000_All_Cutout_Cards_A4.pdf | 37,451,919 | `870e1dba3bcb73420a15f483a5bd06e896d804efd5d3676f300b07a78f6fe04f` |
| Capture_Atlas_28000_All_Answers.pdf | 5,798,190 | `3cbc75a930cdf11c40220a3b98c30ce550ee9c21bd2c95d2579754393d35560d` |
| all_380390_solvable_four_piece_positions.csv.gz | 3,656,523 | `758da92f66ef866355af1a3deccba52e633aa96b191f529bf647a8b99cfdb754` |
| catalog_all_28000.csv | 3,593,803 | `3ec49f8e53dbefd60bb3d8090546c42c05f06ee30f7715f83bbd165bcd585a85` |
| puzzles_all_28000.json | 23,730,464 | `76bd035fc1209bc3cb200eea2c738275786514744db9ae0910e69f6236e2dd65` |
| Capture_Atlas_2800_Full_Encyclopedia.pdf | 5,757,618 | `e3de14129a8c6d1eef82389571c8d81806bc2b07541b9dac7c314328d39835c4` |
| Capture_Atlas_2800_All_Cutout_Cards_A4.pdf | 4,002,593 | `a0347825238efa184484234248c02d3dd8bbc7e92468f2fcb8e40449a60ca8a0` |
| Capture_Atlas_2800_All_Solutions.pdf | 859,124 | `3937cf754af62c34dcac38e55f45b4f8cfcb7755196c47bdd28dfcb08a2a545c` |
| Capture_Lab_240_Puzzle_Book.pdf | 535,989 | `8f0bda8354cf34dfedd39f470df48d9d4732be9f3b083e42a6ea58f5e8c8c5c0` |
| Capture_Lab_240_Cutout_Cards_A4.pdf | 378,899 | `f051bcdf1036bba67580eed242564da9a966691dd89f78c0fe20946d9ff44574` |
| Capture_Lab_240_Answer_Key.pdf | 122,538 | `b89752a23a107e4130eda892140d2c3e22b584e8d3d8369b74871d903af1eaca` |

Some full original data formats, such as the 28,000-record JSON, contain fields not present in the CSV. The Git repository preserves **all 28,000 board setups and one complete winning path per board**, but is not yet an exact byte-for-byte archive of those original data packages.

## Reproducible releases

The automated publication at [Capture Atlas v3 Releases](https://github.com/SaridakisStamatisChristos/boardgames/releases/tag/capture-atlas-28000-v3) is designed to include:

- Combined full 28,000-row puzzle CSV generated from the seven checked-in shards
- Independently regenerated four-piece exhaustive 380,390-position census CSV.gz
- Newly generated full A4 cards, a puzzle book, and solution answer key in PDF
- Seven separate 4–10-piece cut-out card decks and solution books
- SHA256SUMS.txt for the newly built release artifacts

**Verified publication:** [Successful GitHub Actions run #42032236673](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42032236673) produced [20 visible release assets](https://github.com/SaridakisStamatisChristos/boardgames/releases/tag/capture-atlas-28000-v3). All build steps passed. Regenerated PDFs have distinct hashes and typographic layouts from the original ChatGPT files. The regenerated four-piece CSV.gz contains the same 380,390 enumerated winning positions but is **not byte-identical** to the original compressed archive.

**PDF mirror inside Git (2026-11-12):** The three regenerated complete-set PDFs from release v3 (puzzle book, printable A4 cards, and solutions) are now committed as normal Git files in [books/](books/). Their byte counts and SHA-256 hashes match the v3 Release assets, confirmed by the [PDF archiving workflow](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/43171130094). This does not recover the original November 5 PDF binary streams.

## Preservation notes

- Standard GitHub Git blobs are unsuitable for the >100 MB complete ZIP (GitHub's hard per-file limit). Use Release assets or Git LFS for exact binary preservation.
- Preserve any remaining original 2,800-/28,000-puzzle downloads locally until their SHA-256 checksums match uploaded GitHub assets. The original 240-puzzle ZIP and standalone PDFs are already archived under [`originals/`](originals/).
- The release mechanism and verifier are stored alongside the catalog to make the archive robust across platforms.

# Katamino original solver recovery

Recovery source: `Katamino_Expansion_COMPLETE.zip` supplied by the archive owner on 2026-11-05. Original illustrated PDFs are already in `../original-pdfs/` and are not duplicated here.

## Preserved original sources

- [solver.cpp](source/solver.cpp) — C++17 pentomino DFS/exact-cover style enumerator using bitmasks and connected-component pruning.
- [check_shapes.py](source/check_shapes.py) — Python geometric orientation checker.
- [build.py](source/build.py) — independent solution validation, 500/3,000 record construction, and PDF output generation.
- [ORIGINAL_README.md](source/ORIGINAL_README.md) — original project notes.
- [Katamino_3000_Challenges_and_Solutions.json.gz](data/original-json/Katamino_3000_Challenges_and_Solutions.json.gz) — byte-exact original JSON after decompression (3,000 puzzles and 3,271 unsolvable piece sets).
- [Katamino_Starter_500.json.gz](data/original-json/Katamino_Starter_500.json.gz) — byte-exact original starter JSON after decompression.
- [all_subsets.tsv.gz](data/original-json/all_subsets.tsv.gz) — newly rerun enumerator output (not an original ZIP member), preserved for repeatable comparison.

These *.gz artifacts hold the unmodified JSON source bytes. They are gzip-compressed for space and smaller Git objects; decompress using `gzip -dc file.json.gz > file.json`.

## Original SHA-256 digests (uncompressed source)

| Original file | SHA-256 |
|---|---|
| `solver.cpp` | `f44873453a363ad535f74eeb2405e6cdb433a43f07b02f77ad44a44b7a7d309f` |
| `check_shapes.py` | `c4afec4d55ae5ddcaac54dd030338ce8c32b555a461958e002659015e23469cd` |
| `build.py` | `5be4cc9fe40067f06d852d8912641fdd159bc83d2cad26c570aa35ce663f4ae0` |
| `README.md` (archived as `ORIGINAL_README.md`) | `e7f391816d3666fed50151c39f05cdd29a1ac462969ccbd6ea46bf57b0abbdc8` |
| `Katamino_3000_Challenges_and_Solutions.json` | `9921ffd7feb0b01a60da8883d5db3e546e43c0a730f498ba0ba5b1cc690bcd40` |
| `Katamino_Starter_500.json` | `753dc6f04302e16022dfb87c2911a6daa3e70e8eaf56a2579c4b6e03b39a3446` |

## Independent execution performed on 2026-11-05

Compiled original C++ solver using `g++ -O3 -std=c++17 -Wall -Wextra solver.cpp -o solver`. It completed 4,017 tested 3–12-piece combinations: **746 solvable / 3,271 unsolvable** and **39,850,377 search nodes**. There are four nonfatal compiler warnings (two misleading indentation warnings and two unused argument warnings), without altering the original source.

Replayed enumerator records against the recovered JSON: **all 746 free-play puzzle witnesses match exactly**, including capped solution flags, and the complete source JSON contains **3,000 challenges**. The starter JSON has **500 challenges**. `check_shapes.py` ran successfully and reported 12 unique shapes.

**The original 3.3 MB ZIP is not duplicated into the Git tree:** its four PDF files are already separately archived, while the four original source files and both original data JSONs are preserved here. The regenerated `all_subsets.tsv.gz` is provided as a derived artifact.

## Reproduction

```bash
cd games/katamino/source
g++ -O3 -std=c++17 solver.cpp -o solver
./solver > all_subsets.tsv
python3 check_shapes.py
```

`build.py` additionally needs `reportlab`, the DejaVu TTF fonts, and the solver TSV at the original hard-coded absolute directory `/mnt/data/katamino_expansion/all_subsets.tsv`. Adjust the `ROOT` constant in a *working copy* when regenerating outside that environment. Do not mistake the `solutions_2cap` value for a complete solution count.

The 746 solvable figure is conditional on the modeled rule that the straight `I` piece remains vertical; without that convention counts may differ. This collection is unofficial and not affiliated with the original publisher.

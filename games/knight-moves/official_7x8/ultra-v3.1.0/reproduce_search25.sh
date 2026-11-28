#!/bin/sh
# Reproduce the seven development ablations and held-out selection. Does not modify production binaries.
set -eu
cd "$(dirname "$0")"
OUT=${1:-search25-reproduction}
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT HUP INT TERM
for v in 1 2 4 8 6 14 15; do
  ${CLANGXX:-clang++} --target=wasm32 -std=c++23 -O3 -nostdlib -fno-exceptions -fno-rtti -fno-builtin -DORDER_VARIANT=$v native/engine.cpp -Wl,--no-entry -Wl,--export=km_set_cache -Wl,--export=km_history -Wl,--export=km_set_history -Wl,--export=km_weights -Wl,--export=km_input -Wl,--export=km_output -Wl,--export=km_moves -Wl,--export=km_legal -Wl,--export=km_eval -Wl,--export=km_search -Wl,--export-memory -Wl,-z,stack-size=1048576 -o "$TMP/candidate-$v.wasm"
done
node benchmark_search25.js 251 3 "$TMP/candidate-1.wasm" "$TMP/candidate-2.wasm" "$TMP/candidate-4.wasm" "$TMP/candidate-8.wasm" "$TMP/candidate-6.wasm" "$TMP/candidate-14.wasm" "$TMP/candidate-15.wasm" > "$OUT/development.json"
node benchmark_search25.js 982451 5 "$TMP/candidate-15.wasm" > "$OUT/holdout.json"
KM_SEARCH_MODES=2 node benchmark_search25.js 719023 3 "$TMP/candidate-15.wasm" > "$OUT/tactical.json"

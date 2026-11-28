#!/bin/sh
set -eu
cd "$(dirname "$0")"
# Compile both backends in a same-filesystem staging directory. Never expose a
# failed compiler's partial output or publish one new backend before both build.
check_destinations() {
  for output in knight-native knight.wasm; do
    if [ -L "$output" ] || { [ -e "$output" ] && [ ! -f "$output" ]; }; then
      echo "Native output must be a regular file: $output" >&2
      return 1
    fi
  done
}
check_destinations
stage=$(mktemp -d .km-native-build.XXXXXX)
keep=0
trap 'if [ "$keep" = 0 ]; then rm -rf "$stage"; fi' EXIT
trap 'exit 1' HUP INT TERM
${CXX:-g++} -std=c++23 -O3 -Wall -Wextra -Wpedantic engine.cpp -o "$stage/knight-native"
${CLANGXX:-clang++} --target=wasm32 -std=c++23 -O3 -nostdlib -fno-exceptions -fno-rtti -fno-builtin engine.cpp -Wl,--no-entry -Wl,--export=km_set_cache -Wl,--export=km_history -Wl,--export=km_set_history -Wl,--export=km_weights -Wl,--export=km_input -Wl,--export=km_output -Wl,--export=km_moves -Wl,--export=km_legal -Wl,--export=km_eval -Wl,--export=km_search -Wl,--export-memory -Wl,-z,stack-size=1048576 -o "$stage/knight.wasm"
# A compiler may report success without producing a usable output file.
for output in knight-native knight.wasm; do
  if [ -L "$stage/$output" ] || [ ! -f "$stage/$output" ] || [ ! -s "$stage/$output" ]; then
    echo "Missing compiler output: $output" >&2
    exit 1
  fi
done
check_destinations
# Roll back the first replacement if the second rename fails. This protects
# handled publication errors, not concurrent writers or a process/power crash.
if [ -f knight-native ]; then cp -p knight-native "$stage/previous-native"; fi
mv -f "$stage/knight-native" knight-native
if ! mv -f "$stage/knight.wasm" knight.wasm; then
  if [ -f "$stage/previous-native" ]; then
    mv -f "$stage/previous-native" knight-native || keep=1
  else
    rm -f knight-native || keep=1
  fi
  if [ "$keep" = 1 ]; then echo "Native build rollback failed; recovery files: $stage" >&2; fi
  exit 1
fi

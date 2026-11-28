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
# Serialize cooperating writers. A hard kill may leave a stale lock and staging
# directory; fail closed rather than guessing that recovery material is safe.
lock=.km-native-build.lock
if ! mkdir "$lock"; then
  echo "Native build locked: $lock (another build or manual recovery required)" >&2
  exit 1
fi
stage= publishing=0 committed=0 keep=0
cleanup() {
  rc=$?
  trap - EXIT
  trap '' HUP INT TERM
  if [ "$publishing" = 1 ] && [ "$committed" = 0 ]; then
    # A successful same-filesystem rename removes the staged source. Check
    # both outputs, even if a command renamed a file and then returned error.
    for output in knight-native knight.wasm; do
      if [ ! -e "$stage/$output" ]; then
        if [ -f "$stage/previous-$output" ]; then
          mv -f "$stage/previous-$output" "$output" || keep=1
        else
          rm -f "$output" || keep=1
        fi
      fi
    done
  fi
  if [ "$keep" = 1 ]; then
    echo "Native build rollback failed; recovery files: $stage; lock retained: $lock" >&2
    exit 1
  fi
  if [ -n "$stage" ]; then rm -rf "$stage" || rc=1; fi
  rmdir "$lock" || rc=1
  exit "$rc"
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
check_destinations
stage=$(mktemp -d .km-native-build.XXXXXX)
${CXX:-g++} -std=c++23 -O3 -Wall -Wextra -Wpedantic engine.cpp -o "$stage/knight-native"
${CLANGXX:-clang++} --target=wasm32 -std=c++23 -O3 -nostdlib -fno-exceptions -fno-rtti -fno-builtin engine.cpp -Wl,--no-entry -Wl,--export=km_set_cache -Wl,--export=km_history -Wl,--export=km_set_history -Wl,--export=km_weights -Wl,--export=km_input -Wl,--export=km_output -Wl,--export=km_moves -Wl,--export=km_legal -Wl,--export=km_eval -Wl,--export=km_search -Wl,--export=km_search_partition -Wl,--export-memory -Wl,-z,stack-size=1048576 -o "$stage/knight.wasm"
# A compiler may report success without producing a usable output file.
for output in knight-native knight.wasm; do
  if [ -L "$stage/$output" ] || [ ! -f "$stage/$output" ] || [ ! -s "$stage/$output" ]; then
    echo "Missing compiler output: $output" >&2
    exit 1
  fi
done
check_destinations
# Preserve both old outputs before starting publication. This handles ordinary
# failures and caught signals, not hard termination, power loss or readers
# observing the interval between the two independent renames.
for output in knight-native knight.wasm; do
  if [ -f "$output" ]; then cp -p "$output" "$stage/previous-$output"; fi
done
publishing=1
mv -f "$stage/knight-native" knight-native
mv -f "$stage/knight.wasm" knight.wasm
committed=1

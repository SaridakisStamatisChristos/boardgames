#!/bin/sh
set -eu
cd "$(dirname "$0")"
${CXX:-g++} -std=c++23 -O3 -Wall -Wextra -Wpedantic engine.cpp -o knight-native
${CLANGXX:-clang++} --target=wasm32 -std=c++23 -O3 -nostdlib -fno-exceptions -fno-rtti -fno-builtin engine.cpp -Wl,--no-entry -Wl,--export=km_set_cache -Wl,--export=km_history -Wl,--export=km_set_history -Wl,--export=km_weights -Wl,--export=km_input -Wl,--export=km_output -Wl,--export=km_moves -Wl,--export=km_legal -Wl,--export=km_eval -Wl,--export=km_search -Wl,--export-memory -Wl,-z,stack-size=1048576 -o knight.wasm

#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ "$#" -gt 1 ]; then echo 'Usage: sh run_mutation_resolution.sh [new-output-directory]' >&2; exit 2; fi
if [ "$#" -eq 1 ]; then mkdir "$1"; KM_RESOLUTION_OUT=$(cd "$1" && pwd); else KM_RESOLUTION_OUT=$(mktemp -d "$PWD/evidence/campaign21-replay.XXXXXX"); fi
export KM_RESOLUTION_OUT
printf 'New evidence directory: %s\n' "$KM_RESOLUTION_OUT"
for lane in directed precision final fallback; do
  node "campaign21_${lane}.js" > "$KM_RESOLUTION_OUT/${lane}.log" 2>&1 || { cat "$KM_RESOLUTION_OUT/${lane}.log"; exit 1; }
  tail -n 1 "$KM_RESOLUTION_OUT/${lane}.log"
done
python3 campaign21_classify.py > "$KM_RESOLUTION_OUT/resolution-summary.log" || { cat "$KM_RESOLUTION_OUT/resolution-summary.log"; exit 2; }
cat "$KM_RESOLUTION_OUT/resolution-summary.log"

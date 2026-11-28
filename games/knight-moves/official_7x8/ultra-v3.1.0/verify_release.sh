#!/bin/sh
# Reproduce the coverage gates and adversarial verification. Development dependencies only.
set -eu
cd "$(dirname "$0")"
OUT=${1:-verification-output}
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT HUP INT TERM
python test_campaign18_build.py > "$OUT/native-build-fault-tests.txt" 2>&1
python test_campaign19_build.py > "$OUT/native-build-publication-tests.txt" 2>&1
sh native/build.sh
node build.js
npm run test:history > "$OUT/history24-tests.txt" 2>&1
npm run test:search > "$OUT/search25-tests.txt" 2>&1
npm run coverage:extended > "$OUT/node-coverage.txt" 2>&1
cat "$OUT/node-coverage.txt"
python - "$OUT/node-coverage.txt" <<'PYJS'
import re,sys
expected={'advanced.js','benchmark_check.js','benchmark_ultra.js','benchmark.js','build.js','cli.js','engine.js','io_guard.js','lab.js','league.js','native_parallel.js','parallel.js','proof_number.js','research.js','solve.js','ultra_cli.js','ultra.js'}
rows={name:float(branch) for name,branch in re.findall(r'^#\s+([\w.]+\.js)\s*\|\s*[\d.]+\s*\|\s*([\d.]+)\s*\|',open(sys.argv[1]).read(),re.M)}
assert set(rows)==expected, rows
assert all(v>=95 for v in rows.values()), rows
PYJS
${CLANGXX:-clang++} -std=c++23 -O1 -g -fprofile-instr-generate -fcoverage-mapping native/test_adversarial.cpp -o "$TMP/native-coverage"
LLVM_PROFILE_FILE="$TMP/native.profraw" "$TMP/native-coverage" > "$OUT/native-coverage-harness.txt"
${CLANGXX:-clang++} -std=c++23 -O1 -g -fprofile-instr-generate -fcoverage-mapping native/test_history24.cpp -o "$TMP/history24-coverage"
LLVM_PROFILE_FILE="$TMP/history24.profraw" "$TMP/history24-coverage" > "$OUT/history24-coverage-harness.txt"
llvm-profdata merge -sparse "$TMP/native.profraw" "$TMP/history24.profraw" -o "$TMP/native.profdata"
llvm-cov report "$TMP/native-coverage" -object "$TMP/history24-coverage" -instr-profile="$TMP/native.profdata" native/engine.cpp > "$OUT/native-coverage.txt"
llvm-cov export "$TMP/native-coverage" -object "$TMP/history24-coverage" -instr-profile="$TMP/native.profdata" -summary-only native/engine.cpp > "$OUT/native-coverage.json"
python - "$OUT/native-coverage.json" <<'PY'
import json,sys
x=json.load(open(sys.argv[1]))['data'][0]['totals']
assert x['lines']['percent']>=95 and x['branches']['percent']>=95, x
PY
for src in native/test_adversarial.cpp native/test_history.cpp native/test_campaign17.cpp native/test_history24.cpp native/engine.cpp; do
  bin="$TMP/$(basename "$src" .cpp)-san"
  ${CLANGXX:-clang++} -std=c++23 -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all "$src" -o "$bin"
  if [ "$src" = native/engine.cpp ]; then
    status=0
    "$bin" < evidence/repair-sanitizer-input.txt > "$OUT/native-sanitizer-records.jsonl" || status=$?
    python - "$OUT/native-sanitizer-records.jsonl" "$status" <<'PY2'
import json,sys
from collections import Counter
rows=[json.loads(line) for line in open(sys.argv[1])]
assert Counter(r[0] for r in rows)=={0:300,-1:2} and int(sys.argv[2])==2
PY2
  else "$bin"; fi
done
mkdir -p "$TMP/browser" "$TMP/python"
for test in test_browser.py test_forge_browser.py test_ultra_browser.py test_repair_browser.py test_adversarial_browser.py test_repair3_browser.py test_repair4_browser.py test_repair5_browser.py test_repair6_browser.py test_repair10_browser.py test_repair12_browser.py test_campaign14_browser.py test_campaign15_browser.py test_campaign16_browser.py test_campaign17_browser.py test_campaign18_browser.py; do
  status=0
  KM_BROWSER_COVERAGE="$TMP/browser" PYTHONUNBUFFERED=1 timeout --kill-after=10s "${KM_BROWSER_TIMEOUT:-180}s" python "$test" > "$OUT/${test%.py}.txt" 2>&1 || status=$?
  cat "$OUT/${test%.py}.txt"
  if [ "$status" -ne 0 ]; then echo "Browser verification failed: $test (exit $status)" >&2; exit "$status"; fi
done
mkdir -p "$OUT/browser-captures"
cp "$TMP/browser"/*.json "$OUT/browser-captures/"
python test_browser_coverage.py > "$OUT/browser-coverage-unit-tests.txt" 2>&1
python browser_coverage.py "$TMP/browser" > "$OUT/browser-coverage.json"
python - "$OUT/browser-coverage.json" <<'PY'
import sys,json
x=json.load(open(sys.argv[1]));assert x['line_percent']>=95 and x['canonical_range_percent']>=95, x
PY
python campaign18_browser_conditions.py "$TMP/ui-conditions" > "$OUT/ui-conditions.log" 2>&1
mkdir -p "$OUT/ui-conditions"
cp "$TMP/ui-conditions/"* "$OUT/ui-conditions/"
python - "$OUT/ui-conditions/summary.json" <<'PYUI'
import json,sys
x=json.load(open(sys.argv[1]));assert x['percent']>=95 and all(v==0 for v in x['scripts'].values()),x
PYUI
KM_PY_COVERAGE="$TMP/python/.coverage" python test_python_tools.py > "$OUT/python-tests.txt" 2>&1
python -m coverage run --parallel-mode --data-file="$TMP/python/.coverage" --branch test_game_records.py > "$OUT/python-record-tests.txt" 2>&1
python -m coverage run --parallel-mode --data-file="$TMP/python/.coverage" --branch test_gatecheck.py > "$OUT/gatecheck-tests.txt" 2>&1
python -m coverage run --parallel-mode --data-file="$TMP/python/.coverage" --branch test_campaign17_resources.py > "$OUT/resource-tests.txt" 2>&1
python -m coverage combine --data-file="$TMP/python/.coverage" "$TMP/python" > "$OUT/python-combine.txt"
python -m coverage report --data-file="$TMP/python/.coverage" --include='*/train_policy.py,*/run_league.py,*/native/model_header.py,*/game_records.py,*/gatecheck.py,*/atomic_write.py' --fail-under=95 -m > "$OUT/python-coverage.txt"
python -m coverage json --data-file="$TMP/python/.coverage" --include='*/train_policy.py,*/run_league.py,*/native/model_header.py,*/game_records.py,*/gatecheck.py,*/atomic_write.py' -o "$OUT/python-coverage.json"
python - "$OUT/python-coverage.json" <<'PY3'
import json,sys
x=json.load(open(sys.argv[1]))['totals']
if x['percent_statements_covered']<95 or x['percent_branches_covered']<95:
    raise SystemExit('Python statement or branch coverage below 95%: '+str(x))
PY3
echo "Coverage gates passed. See $OUT for reports (JavaScript line and branch metrics are gated; canonical browser execution ranges are gated; raw CDP identity counts are reported)."

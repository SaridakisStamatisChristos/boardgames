#!/usr/bin/env python3
"""Chess Codex VI evidence-first benchmarks.

No strength/SOTA claim. Repeated runs of same workload on recorded CI host,
including full-window oracle comparison. JSON and human-readable Markdown
contain observed data only, not projected timing.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import statistics
import sys
from time import perf_counter_ns

import chess
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"algorithms"))
import reference

def percentiles(ns):
    ordered=sorted(ns)
    return {"median_ns":int(statistics.median(ordered)),
            "p95_ns":int(ordered[min(len(ordered)-1,
                    max(0,int(.95*len(ordered)+.999999)-1))]),
            "min_ns":min(ordered),"max_ns":max(ordered)}

def measure(fun,reps=7,warmups=2):
    for _ in range(warmups):fun()
    times=[]
    value=None
    for _ in range(reps):
        start=perf_counter_ns()
        value=fun()
        times.append(perf_counter_ns()-start)
    return value,percentiles(times)

def cpu_name():
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                return line.partition(":")[2].strip()
    except OSError:
        pass
    return platform.processor() or "not available"

def run(reps=7,warmups=2):
    import chess as _chess
    tasks=[
       ("start_perft_2",lambda:reference.perft(chess.Board(),2)),
       ("start_perft_3",lambda:reference.perft(chess.Board(),3)),
       ("start_perft_4",lambda:reference.perft(chess.Board(),4)),
    ]
    data=[]
    for label,fn in tasks:
        value,stats=measure(fn,reps,warmups)
        data.append({"workload":label,"result":value,**stats})
    # An honest head-to-head: SAME board, same depth, same evaluation,
    # unchanged move ordering, same Python interpreter and runner.
    scenarios=[
        ("initial_position",chess.Board()),
        ("after_e4_e5",reference.replay(["e2e4","e7e5"])),
        ("after_queens_pawn",reference.replay(["d2d4","d7d5",
                                                "c2c4","e7e6"])),
    ]
    for label,b in scenarios:
        for d in (2,3):
            outcomes={}
            for name,algo in [("negamax",reference.negamax),
                              ("alpha_beta",reference.alphabeta)]:
                value,stats=measure(lambda:algo(b.copy(stack=True),d),
                                    reps,warmups)
                outcomes[name]={"value_cp":value.value,"nodes":value.nodes,
                     "move_uci":value.best_move,**stats}
            if outcomes["negamax"]["value_cp"]!=outcomes["alpha_beta"]["value_cp"]:
                raise AssertionError("algorithm mismatch: "+label)
            data.append({"workload":label,"depth":d,
                         "algorithms":outcomes})
    return {"status":"MEASURED_NOT_PROVED",
            "python":platform.python_version(),
            "python_chess_module":_chess.__file__,
            "python_chess_version":getattr(_chess,"__version__","unknown"),
            "os":platform.platform(),
            "machine":platform.machine(),
            "cpu_model":cpu_name(),
            "github_runner":os.getenv("RUNNER_OS","not running in GitHub Actions"),
            "github_sha":os.getenv("GITHUB_SHA","local-run"),
            "repetitions":reps,"warmups":warmups,
            "clock":"time.perf_counter_ns; wall clock; no dedicated CPU isolation",
            "fixed_search":["full root window","integer material evaluator",
               "claim_draw=False","unchanged python-chess move ordering"],
            "results":data,
            "claims_not_supported":[
              "not a comparison of two equally optimized implementations",
              "no SOTA chess strength established",
              "small workload and shared CI runners may distort latency",
              "no general theoretical complexity inferred from empirical data",
            ]}

def report(record):
    lines=["# Volume VI — reproducible CI timings (observed)","",
           "These timings are per-run measurements in an uncontrolled/shared "
           "environment, not an engine-strength or global SOTA claim.","",
           "Python: "+record["python"],
           "CPU: "+record["cpu_model"],
           "System: "+record["os"],
           "Repetitions: "+str(record["repetitions"]),
           "Warmups per workload: "+str(record["warmups"]),"",
           "| Workload | Algorithm | Depth | Nodes / Result | Median (ms) | P95 (ms) |",
           "|---|---|---:|---|---:|---:|"]
    for item in record["results"]:
        if "algorithms" not in item:
            lines.append("| "+item["workload"]+" | perft | - | "+
                  str(item["result"])+" | "+
                  f'{item["median_ns"]/1e6:.3f}'+" | "+
                  f'{item["p95_ns"]/1e6:.3f}'+" |")
            continue
        for label,d in item["algorithms"].items():
            lines.append("| "+item["workload"]+" | "+label+" | "+
                  str(item["depth"])+" | "+
                  str(d["nodes"])+" nodes / "+str(d["value_cp"])+"cp | "+
                  f'{d["median_ns"]/1e6:.3f}'+" | "+
                  f'{d["p95_ns"]/1e6:.3f}'+" |")
    lines+=["","## Validity and caveats",""]
    for c in record["claims_not_supported"]:lines.append("- "+c)
    return "\n".join(lines)+"\n"

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",default="games/chess/build/algorithm-benchmarks")
    p.add_argument("--repetitions",type=int,default=7)
    p.add_argument("--warmups",type=int,default=2)
    a=p.parse_args()
    if a.repetitions<3 or a.warmups<0:
        p.error("bench requires at least 3 measured runs, nonnegative warmups")
    out=Path(a.out)
    out.mkdir(parents=True,exist_ok=True)
    results=run(a.repetitions,a.warmups)
    raw=json.dumps(results,sort_keys=True,indent=2)+"\n"
    (out/"BENCHMARK_RESULTS.json").write_text(raw)
    (out/"BENCHMARK_RESULTS.md").write_text(report(results))
    sha=hashlib.sha256(raw.encode()).hexdigest()
    (out/"BENCHMARK_SHA256.txt").write_text(sha+"  BENCHMARK_RESULTS.json\n")
    print(report(results))

if __name__=="__main__":
    main()

#!/usr/bin/env python3
"""Repeatable wall-clock benchmark for delulu runs.

Runs a command N times (after W warmups), fails loudly if any run exits non-zero,
and reports median / min / p95 / stdev. Optionally saves JSON and compares to a
previous result so speedups are always measured like-for-like.

  bench.py --runs 20 --warmup 3 --label baseline --out bench/baseline.json -- python app.py
  bench.py --runs 20 --label exp-1 --out bench/exp-1.json --compare bench/baseline.json -- python app.py
  bench.py --self-test
"""
import argparse
import json
import os
import platform
import statistics
import subprocess
import sys
import time


def run_once(cmd, setup, shell):
    if setup:
        s = subprocess.run(setup, shell=True, capture_output=True, text=True)
        if s.returncode != 0:
            raise RuntimeError(f"setup command failed ({s.returncode}): {setup}\n{s.stderr[-2000:]}")
    start = time.perf_counter()
    p = subprocess.run(cmd, shell=shell, capture_output=True, text=True)
    elapsed = time.perf_counter() - start
    if p.returncode != 0:
        raise RuntimeError(f"benchmarked command failed ({p.returncode}): {cmd}\n{p.stderr[-2000:]}")
    return elapsed


def percentile(sorted_vals, q):
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    k = (len(sorted_vals) - 1) * q
    lo, hi = int(k), min(int(k) + 1, len(sorted_vals) - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (k - lo)


def summarize(times):
    s = sorted(times)
    return {
        "runs": len(s),
        "median_s": statistics.median(s),
        "min_s": s[0],
        "p95_s": percentile(s, 0.95),
        "stdev_s": statistics.stdev(s) if len(s) > 1 else 0.0,
        "raw_s": times,
    }


def compare(cur, base):
    ratio_med = base["median_s"] / cur["median_s"] if cur["median_s"] else float("inf")
    ratio_p95 = base["p95_s"] / cur["p95_s"] if cur["p95_s"] else float("inf")
    # Compare interquartile ranges (p25..p75) when raw timings are present so a single
    # GC/scheduler spike doesn't mask a real speedup; fall back to min..p95 otherwise.
    if cur.get("raw_s") and base.get("raw_s"):
        cs, bs = sorted(cur["raw_s"]), sorted(base["raw_s"])
        cur_lo, cur_hi = percentile(cs, 0.25), percentile(cs, 0.75)
        base_lo, base_hi = percentile(bs, 0.25), percentile(bs, 0.75)
        overlap = not (cur_hi < base_lo or base_hi < cur_lo)
    else:
        overlap = not (cur["p95_s"] < base["min_s"] or base["p95_s"] < cur["min_s"])
    warnings = []
    for key in ("cmd", "setup", "warmup", "runs", "platform", "python"):
        if cur.get(key) != base.get(key):
            warnings.append(f"{key} differs from baseline: {base.get(key)!r} -> {cur.get(key)!r}")
    if cur.get("host") != base.get("host"):
        warnings.append("measured on a different host than baseline")
    return {"speedup_median": ratio_med, "speedup_p95": ratio_p95, "ranges_overlap": overlap, "warnings": warnings}


def self_test():
    assert percentile([1.0], 0.95) == 1.0
    assert abs(percentile([1.0, 2.0, 3.0, 4.0, 5.0], 0.5) - 3.0) < 1e-9
    a = summarize([2.0, 2.1, 1.9, 2.0, 2.05])
    b = summarize([0.2, 0.21, 0.19, 0.2, 2.5])  # single outlier spike should not cause IQR overlap
    meta = dict(cmd="x", setup=None, warmup=0, host="h", platform="p", python="3.12")
    a.update(meta)
    b.update(meta)
    c = compare(b, a)
    assert 9.9 < c["speedup_median"] < 10.1 and not c["ranges_overlap"] and not c["warnings"], c
    thin = summarize([0.2, 0.21])
    thin.update(meta)
    c_thin = compare(thin, a)
    assert any("runs differs" in w for w in c_thin["warnings"]), c_thin
    try:
        run_once([sys.executable, "-c", "raise SystemExit(3)"], None, False)
        raise AssertionError("non-zero exit must raise")
    except RuntimeError:
        pass
    t = run_once([sys.executable, "-c", "pass"], None, False)
    assert t > 0
    print("bench.py self-test OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", type=int, default=10)
    ap.add_argument("--warmup", type=int, default=2)
    ap.add_argument("--setup", help="shell command run before every timed run (e.g. drop caches)")
    ap.add_argument("--label", default="run")
    ap.add_argument("--out", help="write JSON result here")
    ap.add_argument("--compare", help="baseline JSON to compare against")
    ap.add_argument("--shell", action="store_true", help="run the command through the shell")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("cmd", nargs=argparse.REMAINDER)
    a = ap.parse_args()

    if a.self_test:
        self_test()
        return 0
    cmd = a.cmd[1:] if a.cmd[:1] == ["--"] else a.cmd
    if not cmd:
        ap.error("command required after --")
    if a.runs < 1 or a.warmup < 0:
        ap.error("--runs must be >=1 and --warmup >=0")
    if a.runs < 10:
        print(f"warning: {a.runs} runs is thin evidence; use >=10 for claims", file=sys.stderr)
    target = " ".join(cmd) if a.shell else cmd

    try:
        for _ in range(a.warmup):
            run_once(target, a.setup, a.shell)
        times = [run_once(target, a.setup, a.shell) for _ in range(a.runs)]
    except RuntimeError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    res = summarize(times)
    res.update(label=a.label, cmd=" ".join(cmd), setup=a.setup, warmup=a.warmup,
               host=platform.node(), platform=platform.platform(), python=platform.python_version(),
               timestamp=time.strftime("%Y-%m-%dT%H:%M:%S%z"))
    print(f"[{a.label}] runs={res['runs']} median={res['median_s']:.4f}s min={res['min_s']:.4f}s "
          f"p95={res['p95_s']:.4f}s stdev={res['stdev_s']:.4f}s")
    if res["median_s"] < 0.05:
        print("note: median <50ms — process startup may dominate; consider timing an internal loop", file=sys.stderr)

    if a.compare:
        try:
            with open(a.compare) as f:
                base = json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            print(f"error: cannot read baseline {a.compare}: {e}", file=sys.stderr)
            return 2
        c = compare(res, base)
        res["comparison"] = {"baseline": a.compare, **c}
        print(f"vs {base.get('label', a.compare)}: {c['speedup_median']:.2f}x median, "
              f"{c['speedup_p95']:.2f}x p95" + ("  (ranges overlap: may be noise)" if c["ranges_overlap"] else ""))
        for w in c["warnings"]:
            print(f"warning: {w}", file=sys.stderr)

    if a.out:
        d = os.path.dirname(a.out)
        if d:
            os.makedirs(d, exist_ok=True)
        with open(a.out, "w") as f:
            json.dump(res, f, indent=2)
    return 0


if __name__ == "__main__":
    sys.exit(main())

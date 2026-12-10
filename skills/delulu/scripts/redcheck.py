#!/usr/bin/env python3
"""Red check: prove the test suite can see your change.

Applies each mutation (exact-string swap in one file), runs the test command, and
expects it to FAIL. Every file is restored byte-for-byte afterwards, even on error,
Ctrl-C, or SIGTERM. A mutation that leaves the suite green means the tests are blind there.

  redcheck.py --test "pytest -q" \
      --mutate "src/calc.py::if x < y::if x <= y" \
      --mutate "src/calc.py::return total::return total + 1"

Mutation format: FILE::FIND::REPLACE  (FIND must occur exactly once in FILE; use
--occurrence N to pick the Nth match when it repeats, --sep SEP when code contains '::'
such as Rust/C++/Ruby, or --mutate-json '{"file":...,"find":...,"replace":...}').

  redcheck.py --self-test
Exit codes: 0 all mutations caught (red), 1 at least one stayed green, 2 usage/setup error.
"""
import argparse
import json
import os
import signal
import subprocess
import sys
import tempfile
import time


_stamp = [0.0]


def write_fresh(path, data):
    # Bytecode/build caches (e.g. Python .pyc) key on mtime+size at 1s resolution; a same-size
    # edit within the same second would run stale code, so force a strictly newer mtime.
    with open(path, "wb") as f:
        f.write(data)
    _stamp[0] = max(time.time(), _stamp[0]) + 2
    os.utime(path, (_stamp[0], _stamp[0]))


def parse_mutation(spec, sep="::"):
    if isinstance(spec, dict):
        path, find, replace = spec.get("file", ""), spec.get("find", ""), spec.get("replace")
        if not path or not find or replace is None:
            raise ValueError(f"bad JSON mutation {spec!r}; expected file, find, replace")
        return path, find, str(replace)
    parts = spec.split(sep)
    if len(parts) != 3 or not parts[0] or not parts[1]:
        raise ValueError(f"bad mutation {spec!r}; expected FILE{sep}FIND{sep}REPLACE (use --sep or --mutate-json if code contains {sep!r})")
    return parts[0], parts[1], parts[2]


def apply(path, find, replace, occurrence):
    with open(path, "rb") as f:
        original = f.read()
    text = original.decode("utf-8")
    count = text.count(find)
    if count == 0:
        raise ValueError(f"{path}: FIND text not found: {find!r}")
    if occurrence is None and count > 1:
        raise ValueError(f"{path}: FIND occurs {count} times; pass --occurrence N")
    idx = -1
    for _ in range((occurrence or 1)):
        idx = text.find(find, idx + 1)
        if idx < 0:
            raise ValueError(f"{path}: occurrence {occurrence} out of range ({count} matches)")
    mutated = text[:idx] + replace + text[idx + len(find):]
    write_fresh(path, mutated.encode("utf-8"))
    return original


def run_tests(cmd, timeout):
    try:
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout + p.stderr)[-1500:]
    except subprocess.TimeoutExpired:
        return "timeout", ""


def check(test_cmd, mutations, occurrence, timeout, sep="::"):
    prev_sigterm = signal.getsignal(signal.SIGTERM)

    def _on_sigterm(_signum, _frame):
        raise KeyboardInterrupt("SIGTERM")

    signal.signal(signal.SIGTERM, _on_sigterm)
    try:
        baseline_timeout = timeout if timeout is not None else 900
        t0 = time.monotonic()
        rc, out = run_tests(test_cmd, baseline_timeout)
        baseline_s = time.monotonic() - t0
        if rc != 0:
            print(f"error: test suite is not green before mutating (exit {rc}); fix that first\n{out}", file=sys.stderr)
            return 2
        # Adaptive timeout prevents an infinite-loop mutation from burning 15 minutes.
        eff_timeout = timeout if timeout is not None else min(900, max(30, int(baseline_s * 5) + 15))
        blind = 0
        mtimes = {}
        try:
            for spec in mutations:
                path, find, replace = parse_mutation(spec, sep=sep)
                if path not in mtimes:
                    st = os.stat(path)
                    mtimes[path] = (st.st_atime, st.st_mtime)
                original = apply(path, find, replace, occurrence)
                try:
                    rc, out = run_tests(test_cmd, eff_timeout)
                finally:
                    write_fresh(path, original)
                if rc == 0:
                    blind += 1
                    print(f"GREEN (blind)  {path}: {find!r} -> {replace!r}")
                else:
                    print(f"RED   (caught) {path}: {find!r} -> {replace!r}  [exit {rc}]")
        finally:
            # Content is original again; restoring the original mtime keeps make/git/caches consistent.
            for path, (at, mt) in mtimes.items():
                os.utime(path, (at, mt))
        rc, out = run_tests(test_cmd, baseline_timeout)
        if rc != 0:
            print(f"error: suite not green after restoring files (exit {rc}) — check for flakiness\n{out}", file=sys.stderr)
            return 2
        print(f"{len(mutations) - blind}/{len(mutations)} mutations caught")
        return 1 if blind else 0
    finally:
        signal.signal(signal.SIGTERM, prev_sigterm)


def self_test():
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "m.py")
        with open(src, "w") as f:
            f.write("def f(x):\n    return x + 1\n\ndef g(x):\n    return x\n")
        test = f'{sys.executable} -c "import sys; sys.path.insert(0, {d!r}); import m; assert m.f(1) == 2"'
        before = open(src, "rb").read()
        caught = check(test, [f"{src}::x + 1::x + 2"], None, None)
        assert caught == 0, caught
        blind = check(test, [f"{src}::    return x\n::    return -x\n"], None, 60)
        assert blind == 1, blind
        assert open(src, "rb").read() == before, "file not restored"
        # Mutations containing '::' (Rust/C++/Ruby) work with --sep or JSON specs.
        assert parse_mutation(f"{src}|||std::min(a, b)|||std::max(a, b)", sep="|||") == (
            src, "std::min(a, b)", "std::max(a, b)"
        )
        assert parse_mutation({"file": src, "find": "Foo::bar()", "replace": "Foo::baz()"}) == (
            src, "Foo::bar()", "Foo::baz()"
        )
        try:
            parse_mutation("nofind")
            raise AssertionError("bad spec must raise")
        except ValueError:
            pass
    print("redcheck.py self-test OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--test", help="shell command that runs the test suite")
    ap.add_argument("--mutate", action="append", default=[], help="FILE::FIND::REPLACE (repeatable)")
    ap.add_argument("--mutate-json", action="append", default=[], help='JSON object {"file","find","replace"} (repeatable; safe for "::" in code)')
    ap.add_argument("--sep", default="::", help="delimiter for --mutate (default '::')")
    ap.add_argument("--occurrence", type=int, help="which match of FIND to mutate when it repeats (1-based)")
    ap.add_argument("--timeout", type=int, default=None, help="seconds per test run (default: adaptive from baseline, capped at 900)")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        self_test()
        return 0
    specs = list(a.mutate)
    try:
        for raw in a.mutate_json:
            specs.append(json.loads(raw))
    except json.JSONDecodeError as e:
        print(f"error: bad --mutate-json: {e}", file=sys.stderr)
        return 2
    if not a.test or not specs:
        ap.error("--test and at least one --mutate or --mutate-json are required")
    try:
        return check(a.test, specs, a.occurrence, a.timeout, sep=a.sep)
    except (ValueError, OSError, UnicodeDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""PreToolUse hook: during an active delulu run, ask before editing an existing test file.

A delulu run is active when `.delulu/active` exists at or above the working directory
(the delulu skill creates it when a Run starts and removes it after the final report).
Outside a run this hook prints nothing and exits 0, so it never gets in the way.

  guard_tests.py --self-test
"""
import json
import os
import re
import sys
import tempfile

TEST_PATH = re.compile(
    r"(^|/)(tests?|__tests__|spec|specs|__snapshots__)/"
    r"|(^|/)test_[^/]+$"
    r"|_test\.[^/]+$"
    r"|\.(test|spec)\.[^/]+$"
    r"|Tests?\.[^/]+$"
)


def active_root(start):
    d = os.path.abspath(start)
    while True:
        if os.path.isfile(os.path.join(d, ".delulu", "active")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


BASH_WRITE_HINT = re.compile(
    r"(^|[;&|\s])(sed\s+-i|perl\s+-[a-z]*i|tee\b|rm\b|mv\b|cp\b|truncate\b|git\s+(checkout|restore|rm)\b|python3?\s+-c|ruby\s+-e|node\s+-e)"
)
BASH_REDIRECT_TARGET = re.compile(r"(?:>>?|\|>)\s*[\"']?([^\s\"';&|]+)")
SENTINEL_RE = re.compile(r"\.delulu/active\b")


def _ask(reason):
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": reason,
        }
    }


def decide(event):
    tool_input = event.get("tool_input") or {}
    cwd = event.get("cwd") or os.getcwd()
    cmd = tool_input.get("command")
    if isinstance(cmd, str) and cmd.strip():
        if active_root(cwd) is None:
            return None
        if SENTINEL_RE.search(cmd) and re.search(r"\b(rm|unlink|mv|truncate)\b", cmd):
            return _ask(
                "delulu run active: this removes .delulu/active, which disables the test guard hook. "
                "Approve only if the delulu run is finished."
            )
        redirects_to_test = any(TEST_PATH.search(m.group(1)) for m in BASH_REDIRECT_TARGET.finditer(cmd))
        if redirects_to_test or (BASH_WRITE_HINT.search(cmd) and TEST_PATH.search(cmd)):
            return _ask(
                "delulu run active: this shell command looks like it modifies an existing test file. "
                "Weakening, skipping or loosening tests via Bash is the #1 way ambitious runs cheat."
            )
        return None
    path = tool_input.get("file_path") or tool_input.get("path")
    if not path:
        return None
    if not os.path.isabs(path):
        path = os.path.join(cwd, path)
    if active_root(cwd) is None and active_root(os.path.dirname(path)) is None:
        return None
    # New test files are welcome; only edits to tests that already exist can weaken the net.
    if not os.path.exists(path) or not TEST_PATH.search(path.replace(os.sep, "/")):
        return None
    return _ask(
        f"delulu run active: this edits an existing test ({os.path.basename(path)}). "
        "Weakening, skipping or loosening tests to get green is the #1 way ambitious runs cheat. "
        "Approve only if the test is genuinely wrong or you're adding cases, not relaxing them."
    )


def self_test():
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, "tests"))
        t = os.path.join(d, "tests", "test_x.py")
        src = os.path.join(d, "app.py")
        for p in (t, src):
            open(p, "w").close()
        ev = lambda p: {"cwd": d, "tool_input": {"file_path": p}}
        bev = lambda c: {"cwd": d, "tool_input": {"command": c}}
        assert decide(ev(t)) is None, "inactive run must not interfere"
        assert decide(bev("sed -i 's/a/b/' tests/test_x.py")) is None, "inactive bash must not interfere"
        os.makedirs(os.path.join(d, ".delulu"))
        open(os.path.join(d, ".delulu", "active"), "w").close()
        assert decide(ev(t))["hookSpecificOutput"]["permissionDecision"] == "ask"
        assert decide(ev(src)) is None, "non-test file must pass"
        assert decide(ev(os.path.join(d, "tests", "test_new.py"))) is None, "new test file must pass"
        assert decide(bev("pytest tests/test_x.py")) is None, "running tests via bash must pass"
        assert decide(bev("pytest tests/test_x.py > /tmp/out.log")) is None, "redirecting test output to log must pass"
        assert decide(bev("echo pass > tests/test_x.py"))["hookSpecificOutput"]["permissionDecision"] == "ask"
        assert decide(bev("sed -i 's/assert/pass/' tests/test_x.py"))["hookSpecificOutput"]["permissionDecision"] == "ask"
        assert decide(bev("rm -f .delulu/active"))["hookSpecificOutput"]["permissionDecision"] == "ask"
        assert decide({"cwd": d, "tool_input": {}}) is None
        for p in ("a/b.test.ts", "pkg/foo_test.go", "src/__tests__/x.js", "FooTests.swift", "spec/a_spec.rb"):
            assert TEST_PATH.search(p), p
        for p in ("src/latest.py", "contest/main.py", "src/testing_utils.py"):
            assert not TEST_PATH.search(p), p
    print("guard_tests.py self-test OK")


def main():
    if "--self-test" in sys.argv:
        self_test()
        return 0
    try:
        event = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError) as e:
        print(f"delulu guard_tests: bad hook input: {e}", file=sys.stderr)
        return 0  # never block the user's tool call because of our own parsing problem
    out = decide(event)
    if out:
        print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())

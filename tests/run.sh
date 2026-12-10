#!/usr/bin/env bash
# Self-tests for the bundled scripts. Run from anywhere: tests/run.sh
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
s="$root/skills/delulu/scripts"

python3 "$s/bench.py" --self-test
python3 "$s/redcheck.py" --self-test >/dev/null && echo "redcheck.py self-test OK"
python3 "$root/skills/delulu-ablate/scripts/ablate.py" --self-test
python3 "$root/hooks/guard_tests.py" --self-test

tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
git -C "$tmp" init -q
git -C "$tmp" -c user.email=t@t -c user.name=t commit -q --allow-empty -m "add readme"
git -C "$tmp" -c user.email=t@t -c user.name=t commit -q --allow-empty -m "fix crash on empty input (#3)"
n="$(python3 "$s/bug_mine.py" --repo "$tmp" 2>/dev/null | wc -l | tr -d ' ')"
[ "$n" = "1" ] || { echo "bug_mine.py: expected 1 fix commit, got $n" >&2; exit 1; }
echo "bug_mine.py smoke test OK"

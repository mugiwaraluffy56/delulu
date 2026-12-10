#!/usr/bin/env python3
"""List bug-fix commits from git history, for the bugs->properties lever.

  bug_mine.py [--since 3.years] [--repo .] [--pattern REGEX] [--out bugs.json]

Prints one line per fix-like commit (sha, date, subject, files changed) and
optionally writes JSON. Merge commits are skipped.
"""
import argparse
import json
import os
import re
import subprocess
import sys

DEFAULT_PATTERN = r"\b(fix(e[sd])?|bug|regress(ion)?|crash|hotfix|patch(ed)?|broke(n)?|incorrect|wrong)\b|#\d+"
SEP = "\x1f"
REC = "\x1e"


def mine(repo, since, pattern):
    fmt = f"{REC}%H{SEP}%ad{SEP}%s"
    cmd = ["git", "-C", repo, "log", "--no-merges", "--date=short", f"--pretty=format:{fmt}", "--name-only"]
    if since:
        cmd.append(f"--since={since}")
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"git log failed: {p.stderr.strip()}")
    rx = re.compile(pattern, re.IGNORECASE)
    out = []
    for rec in p.stdout.split(REC):
        rec = rec.strip("\n")
        if not rec:
            continue
        head, _, files = rec.partition("\n")
        sha, date, subject = head.split(SEP, 2)
        if rx.search(subject):
            out.append({"sha": sha, "date": date, "subject": subject,
                        "files": [f for f in files.splitlines() if f.strip()]})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--since", default=None, help="git --since value, e.g. 3.years")
    ap.add_argument("--pattern", default=DEFAULT_PATTERN, help="regex matched against commit subjects")
    ap.add_argument("--out")
    a = ap.parse_args()
    try:
        bugs = mine(a.repo, a.since, a.pattern)
    except (RuntimeError, re.error, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    for b in bugs:
        print(f"{b['sha'][:10]}  {b['date']}  {b['subject']}  ({len(b['files'])} files)")
    print(f"{len(bugs)} fix-like commits", file=sys.stderr)
    if a.out:
        d = os.path.dirname(a.out)
        if d:
            os.makedirs(d, exist_ok=True)
        with open(a.out, "w") as f:
            json.dump(bugs, f, indent=2)
    return 0


if __name__ == "__main__":
    sys.exit(main())

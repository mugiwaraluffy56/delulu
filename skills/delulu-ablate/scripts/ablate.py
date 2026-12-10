#!/usr/bin/env python3
"""Helpers for the delulu-ablate skill.

  ablate.py inventory [--repo .] [--json]
      List agent-facing text files with bytes, lines and ~tokens (bytes/4).

  ablate.py leaks TRANSCRIPT.jsonl [--repo .]
      From a Claude Code stream-json transcript (claude -p --output-format stream-json
      --verbose), list which agent-facing files the agent actually opened (Read/cat/etc.).

  ablate.py blind --run LABEL=WORKTREE[:BASE] ... --out DIR [--seed N]
      Export each run's diff (BASE..HEAD, default HEAD~0 vs merge-base with main) into
      DIR/<random-id>/diff.patch with SHAs, branch names and labels stripped. Writes the
      id->label key to DIR.key.json OUTSIDE the graded dir.

  ablate.py --self-test
"""
import argparse
import json
import os
import random
import re
import subprocess
import sys
import tempfile

AGENT_TEXT = re.compile(
    r"(^|/)(AGENTS|CLAUDE|GEMINI|COPILOT)(\.local)?\.md$"
    r"|(^|/)\.claude/(skills|agents|commands)/.+\.md$"
    r"|(^|/)\.agents/skills/.+\.md$"
    r"|(^|/)\.codex/.+\.md$"
    r"|(^|/)skills/[^/]+/(SKILL\.md|references/.+\.md)$"
    r"|(^|/)(agents|commands)/[^/]+\.md$"
    r"|(^|/)\.cursor/rules/.+"
    r"|(^|/)\.cursorrules$"
    r"|(^|/)\.windsurf/rules/.+"
    r"|(^|/)\.windsurfrules$"
    r"|(^|/)\.clinerules(/.+)?$"
    r"|(^|/)\.github/copilot-instructions\.md$"
    r"|(^|/)\.github/instructions/.+\.instructions\.md$"
    r"|(^|/)\.kiro/steering/.+"
    r"|(^|/)\.qoder/rules/.+"
    r"|(^|/)(docs/)?(architecture|ARCHITECTURE|spec|SPEC|CONVENTIONS|CONTRIBUTING)[^/]*\.md$"
)
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "dist", "build", "__pycache__", ".delulu"}
READ_TOOLS = {"Read", "View", "Open", "read_file", "view_file", "Bash", "run_command"}


def git(repo, *args):
    p = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed in {repo}: {p.stderr.strip()}")
    return p.stdout


def default_base_ref(wt):
    for ref in ("main", "master"):
        p = subprocess.run(["git", "-C", wt, "rev-parse", "--verify", "--quiet", ref], capture_output=True, text=True)
        if p.returncode == 0:
            return ref
    p = subprocess.run(["git", "-C", wt, "symbolic-ref", "--short", "refs/remotes/origin/HEAD"], capture_output=True, text=True)
    if p.returncode == 0 and p.stdout.strip():
        return p.stdout.strip()
    raise RuntimeError(f"could not determine default base branch in {wt}; pass LABEL=WORKTREE:BASE")


def inventory(repo):
    rows = []
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            full = os.path.join(root, f)
            rel = os.path.relpath(full, repo).replace(os.sep, "/")
            if AGENT_TEXT.search(rel):
                size = os.path.getsize(full)
                with open(full, "rb") as fh:
                    lines = fh.read().count(b"\n")
                rows.append({"path": rel, "bytes": size, "lines": lines, "approx_tokens": size // 4})
    return sorted(rows, key=lambda r: -r["bytes"])


def _normalize_rel(raw_path, repo_abs):
    p = raw_path.replace("\\", "/")
    prefix = repo_abs.rstrip("/") + "/"
    if p.startswith(prefix):
        return p[len(prefix):]
    return p.lstrip("./")


def leaks(transcript, repo):
    repo_abs = os.path.abspath(repo).replace("\\", "/")
    agent_files = {r["path"] for r in inventory(repo)}
    # Precompile path-boundary patterns so `sub/AGENTS.md` never falsely matches root `AGENTS.md`.
    patterns = {
        path: re.compile(r"(?:^|[\s\"'=:(\[,])(?:\./|" + re.escape(repo_abs.rstrip("/") + "/") + r")?" + re.escape(path) + r"(?:$|[\s\"')}\],;:])")
        for path in agent_files
    }
    opened = {}
    with open(transcript) as fh:
        for n, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            content = (ev.get("message") or {}).get("content")
            if not isinstance(content, list):
                continue
            for block in content:
                if block.get("type") != "tool_use":
                    continue
                tool = block.get("name") or ""
                if tool not in READ_TOOLS:
                    continue
                tool_input = block.get("input") or {}
                direct_path = tool_input.get("file_path") or tool_input.get("path") or tool_input.get("Path")
                if isinstance(direct_path, str):
                    rel = _normalize_rel(direct_path, repo_abs)
                    if rel in agent_files:
                        opened.setdefault(rel, []).append(f"{tool}@line{n}")
                    continue
                cmd = tool_input.get("command") or tool_input.get("CommandLine") or ""
                if isinstance(cmd, str) and cmd:
                    for path, rx in patterns.items():
                        if rx.search(cmd):
                            opened.setdefault(path, []).append(f"{tool}@line{n}")
    return {"opened": opened, "never_opened": sorted(agent_files - set(opened))}


def blind(runs, out, seed):
    if os.path.exists(out) and os.listdir(out):
        raise RuntimeError(f"{out} exists and is not empty")
    os.makedirs(out, exist_ok=True)
    rng = random.Random(seed)
    key = {}
    ids = set()
    for spec in runs:
        if "=" not in spec:
            raise ValueError(f"bad --run {spec!r}; expected LABEL=WORKTREE[:BASE]")
        label, rest = spec.split("=", 1)
        wt, _, base = rest.partition(":")
        if not base:
            base = git(wt, "merge-base", "HEAD", default_base_ref(wt)).strip()
        diff = git(wt, "diff", "--no-color", "--no-prefix", f"{base}", "--", ".", ":(exclude).delulu")
        # Redact git metadata SHAs without mangling hex literals/colors/UUIDs inside code lines.
        diff = re.sub(r"^index [0-9a-f]+\.\.[0-9a-f]+.*$", "index REDACTED", diff, flags=re.M)
        diff = re.sub(r"^(commit|From) [0-9a-f]{7,40}\b", r"\1 <sha>", diff, flags=re.M)
        rid = None
        while rid is None or rid in ids:
            rid = f"run-{rng.randrange(16**6):06x}"
        ids.add(rid)
        os.makedirs(os.path.join(out, rid))
        with open(os.path.join(out, rid, "diff.patch"), "w") as fh:
            fh.write(diff)
        key[rid] = label
    key_path = out.rstrip("/") + ".key.json"
    with open(key_path, "w") as fh:
        json.dump(key, fh, indent=2)
    return key_path


def self_test():
    assert AGENT_TEXT.search("AGENTS.md") and AGENT_TEXT.search("sub/CLAUDE.md")
    assert AGENT_TEXT.search(".cursor/rules/a.mdc") and AGENT_TEXT.search("skills/x/SKILL.md")
    assert AGENT_TEXT.search(".github/instructions/api.instructions.md") and AGENT_TEXT.search(".agents/skills/foo/SKILL.md")
    assert AGENT_TEXT.search("docs/architecture.md") and AGENT_TEXT.search(".clinerules")
    assert not AGENT_TEXT.search("README.md") and not AGENT_TEXT.search("src/agents.py")
    with tempfile.TemporaryDirectory() as d:
        repo = os.path.join(d, "r")
        os.makedirs(os.path.join(repo, ".cursor", "rules"))
        os.makedirs(os.path.join(repo, "sub"))
        open(os.path.join(repo, "AGENTS.md"), "w").write("x" * 400 + "\n")
        open(os.path.join(repo, "sub", "AGENTS.md"), "w").write("z\n")
        open(os.path.join(repo, ".cursor", "rules", "a.mdc"), "w").write("y\n")
        open(os.path.join(repo, "main.py"), "w").write("COLOR = 0xdeadbeef\nprint(1)\n")
        inv = inventory(repo)
        assert [r["path"] for r in inv] == ["AGENTS.md", ".cursor/rules/a.mdc", "sub/AGENTS.md"], inv
        assert inv[0]["approx_tokens"] == 100
        t = os.path.join(d, "t.jsonl")
        with open(t, "w") as fh:
            # Reading sub/AGENTS.md must NOT falsely mark root AGENTS.md as opened.
            fh.write(json.dumps({"message": {"content": [{"type": "tool_use", "name": "Read",
                                 "input": {"file_path": repo + "/sub/AGENTS.md"}}]}}) + "\nnot json\n")
        lk = leaks(t, repo)
        assert list(lk["opened"]) == ["sub/AGENTS.md"], lk
        assert lk["never_opened"] == [".cursor/rules/a.mdc", "AGENTS.md"], lk
        # Verify default_base_ref works on master-branch repos and blind() preserves hex literals.
        subprocess.run(["git", "-C", repo, "init", "-q", "-b", "master"], check=True)
        c = ["git", "-C", repo, "-c", "user.email=t@t", "-c", "user.name=t"]
        subprocess.run(c + ["add", "-A"], check=True)
        subprocess.run(c + ["commit", "-qm", "base"], check=True)
        open(os.path.join(repo, "main.py"), "w").write("COLOR = 0xdeadbeef\nprint(2)\n")
        out = os.path.join(d, "blind")
        key_path = blind([f"A={repo}"], out, 1)
        (rid,) = os.listdir(out)
        patch = open(os.path.join(out, rid, "diff.patch")).read()
        assert "print(2)" in patch and "0xdeadbeef" in patch and "index REDACTED" in patch, patch
        assert json.load(open(key_path)) == {rid: "A"} and not key_path.startswith(out + os.sep)
    print("ablate.py self-test OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    a = sub.add_parser("inventory")
    a.add_argument("--repo", default=".")
    a.add_argument("--json", action="store_true")
    b = sub.add_parser("leaks")
    b.add_argument("transcript")
    b.add_argument("--repo", default=".")
    c = sub.add_parser("blind")
    c.add_argument("--run", action="append", required=True)
    c.add_argument("--out", required=True)
    c.add_argument("--seed", type=int, default=None)
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return 0
    try:
        if args.cmd == "inventory":
            rows = inventory(args.repo)
            if args.json:
                print(json.dumps(rows, indent=2))
            else:
                for r in rows:
                    print(f"{r['bytes']:>8} B {r['lines']:>5} lines ~{r['approx_tokens']:>6} tok  {r['path']}")
                print(f"{sum(r['bytes'] for r in rows):>8} B total, ~{sum(r['approx_tokens'] for r in rows)} tokens, {len(rows)} files")
        elif args.cmd == "leaks":
            print(json.dumps(leaks(args.transcript, args.repo), indent=2))
        elif args.cmd == "blind":
            key = blind(args.run, args.out, args.seed)
            print(f"blinded runs in {args.out}; key (keep away from the judge): {key}")
        else:
            ap.print_help()
            return 2
    except (RuntimeError, ValueError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

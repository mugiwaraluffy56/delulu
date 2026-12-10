#!/usr/bin/env bash
# Install the delulu skills + judge agent into Claude Code (user scope by default).
#   ./install.sh            -> ~/.claude/{skills/*,agents/delulu-judge.md,commands/judge.md} (symlinks)
#   ./install.sh --project  -> ./.claude/... of the current directory
#   ./install.sh --copy     -> copy instead of symlink
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
dest="$HOME/.claude"
mode=link
for arg in "$@"; do
  case "$arg" in
    --project) dest="$PWD/.claude" ;;
    --copy) mode=copy ;;
    -h|--help) sed -n '2,5p' "$0"; exit 0 ;;
    *) echo "unknown option: $arg" >&2; exit 2 ;;
  esac
done

mkdir -p "$dest/skills" "$dest/agents"

place() {
  local src="$1" dst="$2"
  if [ -e "$dst" ] || [ -L "$dst" ]; then
    if [ -L "$dst" ] && [ "$(readlink "$dst")" = "$src" ]; then
      echo "ok (already linked): $dst"; return
    fi
    echo "refusing to overwrite existing $dst — remove it first" >&2; exit 1
  fi
  if [ "$mode" = link ]; then ln -s "$src" "$dst"; else cp -R "$src" "$dst"; fi
  echo "installed: $dst"
}

for skill in "$here"/skills/*/; do
  skill="${skill%/}"
  place "$skill" "$dest/skills/$(basename "$skill")"
done
place "$here/agents/delulu-judge.md" "$dest/agents/delulu-judge.md"
mkdir -p "$dest/commands"
place "$here/commands/judge.md" "$dest/commands/judge.md"
echo "note: the test-edit guard hook only ships with the plugin install (/plugin install delulu@delulu)"
python3 "$here/skills/delulu/scripts/bench.py" --self-test
python3 "$here/skills/delulu/scripts/redcheck.py" --self-test >/dev/null && echo "redcheck.py self-test OK"

#!/usr/bin/env bash
# Remove what install.sh added. Only removes links/copies that point back to this checkout.
#   ./uninstall.sh            -> from ~/.claude
#   ./uninstall.sh --project  -> from ./.claude of the current directory
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
dest="$HOME/.claude"
for arg in "$@"; do
  case "$arg" in
    --project) dest="$PWD/.claude" ;;
    -h|--help) sed -n '2,4p' "$0"; exit 0 ;;
    *) echo "unknown option: $arg" >&2; exit 2 ;;
  esac
done

drop() {
  local src="$1" dst="$2"
  if [ -L "$dst" ]; then
    if [ "$(readlink "$dst")" = "$src" ]; then rm "$dst"; echo "removed: $dst"; return; fi
    echo "skipped (links elsewhere): $dst" >&2; return
  fi
  if [ -e "$dst" ]; then
    # A --copy install: remove only if it matches this checkout exactly.
    if diff -rq "$src" "$dst" >/dev/null 2>&1; then rm -rf "$dst"; echo "removed: $dst"
    else echo "skipped (modified copy, remove by hand): $dst" >&2; fi
    return
  fi
  echo "not installed: $dst"
}

for skill in "$here"/skills/*/; do
  skill="${skill%/}"
  drop "$skill" "$dest/skills/$(basename "$skill")"
done
drop "$here/agents/delulu-judge.md" "$dest/agents/delulu-judge.md"
drop "$here/commands/judge.md" "$dest/commands/judge.md"

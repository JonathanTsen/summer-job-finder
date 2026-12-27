#!/bin/sh
# Links the skill into Claude Code (~/.claude/skills) and Codex (~/.agents/skills).
# Never replaces something that is already there.
set -eu
src="$(cd "$(dirname "$0")" && pwd)/skills/summer-job-finder"
fail=0
for dir in "$HOME/.claude/skills" "$HOME/.agents/skills"; do
  dest="$dir/summer-job-finder"
  mkdir -p "$dir"
  if [ -L "$dest" ] && [ "$(readlink "$dest")" = "$src" ]; then
    echo "ok (already linked): $dest"
  elif [ -e "$dest" ] || [ -L "$dest" ]; then
    echo "skipped, something else is already there: $dest" >&2
    fail=1
  else
    ln -s "$src" "$dest"
    echo "linked: $dest"
  fi
done
exit $fail

#!/usr/bin/env bash
# Installs the large third-party skills that are NOT committed (kept out of git by size).
# Pinned to the commits reviewed on 2026-12-21. Re-review before changing a pin.
set -euo pipefail
cd "$(dirname "$0")/.."
install_pinned () {  # repo, commit, target dir
  local repo="$1" sha="$2" dst=".claude/skills/$3"
  if [ -f "$dst/SKILL.md" ]; then echo "ok  $3 (already installed)"; return; fi
  rm -rf "$dst"; git clone -q "https://github.com/$repo.git" "$dst"
  git -C "$dst" checkout -q "$sha"; rm -rf "$dst/.git"; echo "new $3 @ ${sha:0:7}"
}
install_pinned Aaryan1524/Visualize b4811cf visualize   # ~139 MB, needs Node 24+ and Chrome/Chromium

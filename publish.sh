#!/usr/bin/env bash
# Rebuild the Finds page and push it to GitHub Pages.
# The intended remote is https://github.com/CheckYourFace13/chrome-siren-finds
# (public GitHub Pages at https://checkyourface13.github.io/chrome-siren-finds/).
# This script is a no-op with a clear error until that repo exists and git can push.

set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

python3 "$ROOT/build.py"

# Refuse to publish if any Amazon link is missing the locked tag.
if ! grep -E 'https://www\.amazon\.com/[^"[:space:]]+' index.html | grep -q 'tag=chromesiren-20'; then
  echo "error: no chromesiren-20 Amazon links in index.html" >&2
  exit 1
fi
if grep -E 'https://www\.amazon\.com/[^"[:space:]]+' index.html | grep -v 'tag=chromesiren-20'; then
  echo "error: found an Amazon link without tag=chromesiren-20" >&2
  exit 1
fi
if grep -E '[?&]tag=' index.html | grep -v 'tag=chromesiren-20'; then
  echo "error: found a tag other than chromesiren-20" >&2
  exit 1
fi

REMOTE_URL="${FINDS_REMOTE:-https://github.com/CheckYourFace13/chrome-siren-finds.git}"

if [[ ! -d .git ]]; then
  git init -b main
  git add -A
  git -c user.useConfigOnly=true commit -m "Publish Chrome Siren Finds" || {
    echo "error: git commit failed. Set user.name and user.email, or create the GitHub repo first and tell the bot." >&2
    exit 1
  }
fi

if ! git remote get-url origin >/dev/null 2>&1; then
  git remote add origin "$REMOTE_URL"
fi

# Keep the worktree clean, then push main. GitHub Pages should serve / from the main branch.
if [[ -n "$(git status --porcelain)" ]]; then
  git add -A
  git commit -m "Update Chrome Siren Finds"
fi

if ! git push -u origin main; then
  cat >&2 <<MSG
error: could not push to $REMOTE_URL

To finish publishing, Christopher needs to:
  1. Create a public GitHub repo named chrome-siren-finds under the CheckYourFace13 account (empty is fine). This is free — no new paid registration.
  2. Tell me it is ready (or run: gh auth login in this environment).
  3. I will push this folder, turn on GitHub Pages from the main branch (root), and confirm the live URL:
     https://checkyourface13.github.io/chrome-siren-finds/
MSG
  exit 1
fi

echo "Pushed to origin. Pages URL: https://checkyourface13.github.io/chrome-siren-finds/"

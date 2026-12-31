#!/bin/sh
# Push the held stack in one shot. Run from anywhere; stops at the first failure.
#
#   scripts/push_stack.sh --dry-run "build message"   # everything except the two pushes
#   scripts/push_stack.sh "build message"             # stamp, commit if needed, push main and gh-pages
#
# gh-pages carries the same tree as main but on its own line of commits, so a plain
# push of the main commit is never a fast-forward. The commit made here has the
# build's tree and origin/gh-pages as its parent: that is a fast-forward, and
# nothing is forced.
set -eu
cd "$(dirname "$0")/.."
DRY=0
if [ "${1:-}" = "--dry-run" ]; then DRY=1; shift; fi
MSG=${1:-"site update"}
TOKEN=/home/sandbox/.vault/erd-313-github-push-token-a05e8c/password
NAME="ERD 313 build"
MAIL="build@erd313.local"

git fetch --quiet origin main
git fetch --quiet origin gh-pages:refs/remotes/origin/gh-pages
if ! git merge-base --is-ancestor origin/main HEAD; then
  echo "origin/main has moved past this branch: stop and rebase before pushing"
  exit 1
fi
LIVE=$(git show origin/main:index.html | sed -n 's/.*main\.js?v=\([0-9A-Za-z._-]*\).*/\1/p' | head -1)
case "$LIVE" in ''|*[!0-9]*) echo "cannot read the live version (got '$LIVE')"; exit 1;; esac
NEXT=$((LIVE + 1))
echo "live v$LIVE -> stamping v$NEXT"

python3 scripts/hash_chunks.py --apply >/dev/null
python3 scripts/build_site.py --version "$NEXT"
python3 scripts/build_site.py --check
for f in $(git diff --name-only | grep '\.js$' || true); do cp "$f" /tmp/chk.mjs; node --check /tmp/chk.mjs || { echo "syntax error in $f"; exit 1; }; done

git -c gc.auto=0 add -A
if git diff --cached --quiet; then
  echo "tree already stamped v$NEXT: nothing to commit"
else
  git -c gc.auto=0 -c user.name="$NAME" -c user.email="$MAIL" commit -q -m "$MSG"
fi
HEAD_SHA=$(git rev-parse HEAD)
TREE=$(git rev-parse HEAD^{tree})
if [ "${SKIP_GH:-0}" = "1" ]; then GH=""; else
GH=$(GIT_AUTHOR_NAME="$NAME" GIT_AUTHOR_EMAIL="$MAIL" GIT_COMMITTER_NAME="$NAME" GIT_COMMITTER_EMAIL="$MAIL" \
  git commit-tree "$TREE" -p origin/gh-pages -m "$MSG")
fi
echo "main commit $HEAD_SHA, gh-pages commit ${GH:-skipped} (tree $TREE)"

if [ "$DRY" = "1" ]; then
  echo "dry run: nothing pushed"
  exit 0
fi

[ -r "$TOKEN" ] || { echo "no push token at $TOKEN"; exit 1; }
umask 077
printf 'https://x-access-token:%s@github.com\n' "$(cat "$TOKEN")" > /tmp/.gc
trap 'rm -f /tmp/.gc' EXIT INT TERM
git -c credential.helper="store --file=/tmp/.gc" push --quiet origin "$HEAD_SHA:refs/heads/main"
if [ -n "$GH" ]; then git -c credential.helper="store --file=/tmp/.gc" push --quiet origin "$GH:refs/heads/gh-pages"; fi
echo "pushed main=$HEAD_SHA gh-pages=$GH"

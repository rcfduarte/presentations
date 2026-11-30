#!/usr/bin/env bash
# Publish a built Slidev deck to GitHub Pages (gh-pages branch, one orphan commit).
#
#   scripts/publish-pages.sh <slug> <dist-dir>   add or replace one deck
#   scripts/publish-pages.sh --remove <slug>     take one deck off the site
#   scripts/publish-pages.sh --index-only        regenerate the index page only
#
# The deck must already be built with:  slidev build --base /presentations/<slug>/ --out dist
# Only the built output is published; deck source never enters this repo.
# The current gh-pages tree is fetched, the deck is merged into it, the index page is
# regenerated, and the result is force-pushed as a single parentless commit, so the
# branch never accumulates history. Any file over 50 MB is re-encoded (mp4/webm/mov)
# in the staged copy; anything still over 95 MB, or a site over 900 MB, aborts.
set -euo pipefail

REMOTE="${PAGES_REMOTE:-git@github.com:rcfduarte/presentations.git}"
BRANCH=gh-pages
BASE_PREFIX=/presentations
REENCODE_MB=50
MAX_FILE_MB=95
MAX_SITE_MB=900
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

usage() { sed -n '2,6p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }

mode=add slug="" dist=""
case "${1:-}" in
  --remove) mode=remove; slug="${2:-}"; [ -n "$slug" ] || usage ;;
  --index-only) mode=index ;;
  ""|-h|--help) usage ;;
  *) slug="$1"; dist="${2:-}"; [ -n "$dist" ] || usage ;;
esac
if [ -n "$slug" ] && ! [[ "$slug" =~ ^[a-z0-9][a-z0-9-]*$ ]]; then
  echo "error: slug must be lowercase letters, digits and hyphens: $slug" >&2; exit 2
fi

if [ "$mode" = add ]; then
  dist="$(cd "$dist" && pwd)"
  [ -f "$dist/index.html" ] || { echo "error: $dist/index.html not found (build the deck first)" >&2; exit 1; }
  if ! grep -q "$BASE_PREFIX/$slug/" "$dist/index.html"; then
    echo "error: $dist was not built with --base $BASE_PREFIX/$slug/" >&2; exit 1
  fi
fi

tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
site="$tmp/site"; mkdir -p "$site"
git init -q "$tmp/repo"
git -C "$tmp/repo" config core.autocrlf false   # publish bytes exactly as built
if git -C "$tmp/repo" fetch -q --depth 1 "$REMOTE" "$BRANCH" 2>/dev/null; then
  git -C "$tmp/repo" archive FETCH_HEAD | tar -x -C "$site"
  echo "fetched current $BRANCH tree"
else
  echo "no $BRANCH branch yet; starting an empty site"
fi

case "$mode" in
  add)
    rm -rf "${site:?}/$slug"; mkdir -p "$site/$slug"
    cp -a "$dist/." "$site/$slug/"
    # Re-encode oversized media in the staged copy only.
    while IFS= read -r -d '' f; do
      mb=$(( $(stat -c %s "$f") / 1048576 ))
      case "${f,,}" in
        *.mp4|*.mov|*.m4v) args=(-c:v libx264 -preset slow -crf 28 -c:a aac -b:a 96k -movflags +faststart) ;;
        *.webm) args=(-c:v libvpx-vp9 -crf 40 -b:v 0 -row-mt 1 -c:a libopus -b:a 64k) ;;
        *) echo "error: ${f#"$site"/} is ${mb} MB and is not a video I can re-encode" >&2; exit 1 ;;
      esac
      out="$tmp/reenc.${f##*.}"
      ffmpeg -nostdin -loglevel error -y -i "$f" -vf "scale='min(1920,iw)':-2" "${args[@]}" "$out"
      mv "$out" "$f"
      echo "re-encoded ${f#"$site"/}: ${mb} MB -> $(( $(stat -c %s "$f") / 1048576 )) MB"
    done < <(find "$site/$slug" -type f -size +"${REENCODE_MB}"M -print0)
    ;;
  remove)
    [ -d "$site/$slug" ] || { echo "error: $slug is not on the site" >&2; exit 1; }
    rm -rf "${site:?}/$slug"
    ;;
esac

python3 -I "$HERE/make-index.py" "$site" "$BASE_PREFIX"
touch "$site/.nojekyll"

big="$(find "$site" -type f -size +"${MAX_FILE_MB}"M)"
[ -z "$big" ] || { echo "error: files over ${MAX_FILE_MB} MB:" >&2; echo "$big" >&2; exit 1; }
total_mb=$(( $(du -sb "$site" | cut -f1) / 1048576 ))
[ "$total_mb" -le "$MAX_SITE_MB" ] || { echo "error: site is ${total_mb} MB (limit ${MAX_SITE_MB})" >&2; exit 1; }

export GIT_DIR="$tmp/repo/.git" GIT_WORK_TREE="$site"
git add -A
tree="$(git write-tree)"
msg="Publish site ($(date -u +%Y-%m-%dT%H:%MZ)): ${mode} ${slug:-index}"
commit="$(git -c user.name="$(git -C "$HERE" config user.name)" -c user.email="$(git -C "$HERE" config user.email)" commit-tree "$tree" -m "$msg")"
git push -q --force "$REMOTE" "$commit:refs/heads/$BRANCH"
unset GIT_DIR GIT_WORK_TREE

echo "pushed $BRANCH as orphan commit ${commit:0:10}"
echo "per-deck size:"
for d in "$site"/*/; do [ -f "$d/index.html" ] && printf '  %-48s %s\n' "$(basename "$d")" "$(du -sh "$d" | cut -f1)"; done
echo "total site: $(du -sh "$site" | cut -f1) (${total_mb} MB)"
[ "$mode" = add ] && echo "url: https://rcfduarte.github.io$BASE_PREFIX/$slug/"
exit 0

set -eu
url=$(git remote get-url origin)
host=${url#*://}; host=${host%%/*}; host=${host##*@}; host=${host%%:*}
if [ "$host" = ssh.github.com ]; then host=github.com; fi
if [ -z "${GH_HOST:-}" ] && [ -n "$host" ] && gh auth token --hostname "$host" >/dev/null 2>&1; then export GH_HOST="$host"; fi
if [ -z "${GH_REPO:-}" ] && [ -n "$host" ] && [ "${GH_HOST:-}" = "$host" ]; then
  case "$url" in *://*) repo=${url#*://}; repo=${repo#*/} ;; *) repo=${url#*:} ;; esac
  repo=${repo#/}; repo=${repo%/}; export GH_REPO="$host/${repo%.git}"
fi
live=$(gh api --paginate 'repos/{owner}/{repo}/releases' --jq '.[] | select(.tag_name == env.REL_TAG and (.draft | not)) | .id')
if [ -n "$live" ]; then echo "$REL_TAG is already on GitHub"; exit 0; fi
set --
for f in "$REL_ARTIFACTS"/* "$REL_ARTIFACTS"/.[!.]*; do
  if [ -e "$f" ]; then set -- "$@" "$f"; fi
done
if [ -n "${REL_PRERELEASE:-}" ]; then set -- "$@" --prerelease; fi
if [ -n "${REL_LATEST:-}" ]; then set -- "$@" "--latest=$REL_LATEST"; fi
gh release create "$REL_TAG" "$@" --title "$REL_PACKAGE $REL_VERSION" --notes-file "$REL_NOTES"

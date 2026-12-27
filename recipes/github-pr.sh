set -eu
url=$(git remote get-url origin)
host=${url#*://}; host=${host%%/*}; host=${host##*@}; host=${host%%:*}
if [ "$host" = ssh.github.com ]; then host=github.com; fi
if [ -z "${GH_HOST:-}" ] && [ -n "$host" ] && gh auth token --hostname "$host" >/dev/null 2>&1; then export GH_HOST="$host"; fi
if [ -z "${GH_REPO:-}" ] && [ -n "$host" ] && [ "${GH_HOST:-}" = "$host" ]; then
  case "$url" in *://*) repo=${url#*://}; repo=${repo#*/} ;; *) repo=${url#*:} ;; esac
  repo=${repo#/}; repo=${repo%/}; export GH_REPO="$host/${repo%.git}"
fi
owner=$(gh api 'repos/{owner}/{repo}' --jq .owner.login)
number=$(gh api "repos/{owner}/{repo}/pulls?state=open&head=$owner:$REL_BRANCH&base=$REL_BASE" --jq '.[0].number // empty')
if [ -n "$number" ]; then
  gh api --method PATCH "repos/{owner}/{repo}/pulls/$number" -f title="$REL_TITLE" -F body=@"$REL_BODY" --jq .html_url
else
  gh api --method POST 'repos/{owner}/{repo}/pulls' -f title="$REL_TITLE" -f head="$REL_BRANCH" -f base="$REL_BASE" -F body=@"$REL_BODY" --jq .html_url
fi

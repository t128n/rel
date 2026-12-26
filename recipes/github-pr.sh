set -eu
owner=$(gh api 'repos/{owner}/{repo}' --jq .owner.login)
number=$(gh api "repos/{owner}/{repo}/pulls?state=open&head=$owner:$REL_BRANCH&base=$REL_BASE" --jq '.[0].number // empty')
if [ -n "$number" ]; then
  gh api --method PATCH "repos/{owner}/{repo}/pulls/$number" -f title="$REL_TITLE" -F body=@"$REL_BODY" --jq .html_url
else
  gh api --method POST 'repos/{owner}/{repo}/pulls' -f title="$REL_TITLE" -f head="$REL_BRANCH" -f base="$REL_BASE" -F body=@"$REL_BODY" --jq .html_url
fi

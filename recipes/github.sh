set -eu
live=$(gh api --paginate 'repos/{owner}/{repo}/releases' --jq '.[] | select(.tag_name == env.REL_TAG and (.draft | not)) | .id')
if [ -n "$live" ]; then echo "$REL_TAG is already on GitHub"; exit 0; fi
set --
for f in "$REL_ARTIFACTS"/*; do
  if [ -e "$f" ]; then set -- "$@" "$f"; fi
done
gh release create "$REL_TAG" "$@" --title "$REL_PACKAGE $REL_VERSION" --notes-file "$REL_NOTES"

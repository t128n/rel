set -eu
name=$(node -p 'require("./package.json").name')
version=$(node -p 'require("./package.json").version')
if [ "$version" != "$REL_VERSION" ]; then
  echo "package.json says $version, not $REL_VERSION; add it to version-files in .rel.yml" >&2; exit 1
fi
if [ "$(npm view "$name@$REL_VERSION" version 2>/dev/null || true)" = "$REL_VERSION" ]; then
  echo "$name@$REL_VERSION is already on npm"; exit 0
fi
if [ -n "${REL_PRERELEASE:-}" ]; then npm publish --tag "$REL_PRERELEASE"; else npm publish; fi

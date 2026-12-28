#!/bin/sh
set -eu
mkdir -p dist
if [ -n "${REL_VERSION:-}" ]; then
  if [ -z "${PREBUILT:-}" ]; then echo "a release needs the binaries for every platform; merge the release pull request instead" >&2; exit 1; fi
  for name in rel-linux-x86_64 rel-linux-arm64 rel-macos-arm64; do
    if ! grep -aqF "rel $REL_VERSION" "$PREBUILT/$name"; then echo "$PREBUILT/$name isn't rel $REL_VERSION" >&2; exit 1; fi
    cp "$PREBUILT/$name" dist/
  done
  exit 0
fi
case "$(uname -sm)" in
  "Linux x86_64") target=linux-x64 name=rel-linux-x86_64 ;;
  "Linux aarch64") target=linux-arm64 name=rel-linux-arm64 ;;
  "Darwin arm64") target=macos-arm64 name=rel-macos-arm64 ;;
  *) echo "rel has no release build for $(uname -sm)" >&2; exit 1 ;;
esac
blood pkg fetch
BLOOD_CPU=generic blood build rel.main --release --target "$target" -o "dist/$name"

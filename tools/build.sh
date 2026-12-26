#!/bin/sh
set -eu
case "$(uname -sm)" in
  "Linux x86_64") target=linux-x64 name=rel-linux-x86_64 ;;
  "Darwin arm64") target=macos-arm64 name=rel-macos-arm64 ;;
  *) echo "rel has no release build for $(uname -sm)" >&2; exit 1 ;;
esac
blood pkg lock
mkdir -p dist
BLOOD_CPU=generic blood build rel.main --release --target "$target" -o "dist/$name"

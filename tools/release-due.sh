#!/bin/sh
set -eu
version=$(sed -n 's/^version: *//p' .rel.yml)
tagged=$(git ls-remote origin "refs/tags/rel@$version" "refs/tags/v$version" | head -1 | cut -f1)
if [ -z "$tagged" ] || [ "$tagged" = "$(git rev-parse HEAD)" ]; then echo true; else echo false; fi

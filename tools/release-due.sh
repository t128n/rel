#!/bin/sh
set -eu
version=$(sed -n 's/^version: *//p' .rel.yml)
tagged=$(git ls-remote origin "refs/tags/v$version" | cut -f1)
if [ -z "$tagged" ] || [ "$tagged" = "$(git rev-parse HEAD)" ]; then echo true; else echo false; fi

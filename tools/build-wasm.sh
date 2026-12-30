#!/bin/sh
# Builds the part of rel that the demo on the website runs: tools/build-wasm.sh
set -eu
cd "$(dirname "$0")/.."
if [ -z "${BLOOD_WASM_LD:-}" ] && ! command -v wasm-ld >/dev/null; then
  for ld in /usr/bin/wasm-ld-* /usr/lib/llvm-*/bin/wasm-ld; do
    if [ -x "$ld" ]; then export BLOOD_WASM_LD="$ld"; fi
  done
  if [ -z "${BLOOD_WASM_LD:-}" ]; then echo "the demo needs wasm-ld, which comes with LLD: install lld, or set BLOOD_WASM_LD" >&2; exit 1; fi
fi
blood pkg fetch
blood build --target wasm32 --emit cdylib --release --opt z --lto full -o website/src/lib/rel.wasm

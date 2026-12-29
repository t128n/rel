#!/bin/sh
# Runs the end-to-end tests with a build of rel: tests/e2e/run.sh ./rel
# More arguments go to `blood test`, such as `-k "pull request"`.
set -eu
rel=$1; shift
full() { (cd "$1" && if [ -n "${MSYSTEM:-}" ]; then pwd -W; else pwd; fi); }
E2E_REL=$(full "$(dirname "$rel")")/$(basename "$rel")
cd "$(dirname "$0")"
E2E_ROOT=$(full ../..)
E2E_BIN=$(full .)/dist
export E2E_REL E2E_ROOT E2E_BIN
exe=; if [ -n "${MSYSTEM:-}" ]; then exe=.exe; fi
blood pkg fetch
mkdir -p dist
blood build e2e.gh.main -o "dist/gh$exe"
blood build e2e.npm.main -o "dist/npm$exe"
BLOOD_TEST_TIMEOUT_MS=${BLOOD_TEST_TIMEOUT_MS:-180000} blood test "$@"

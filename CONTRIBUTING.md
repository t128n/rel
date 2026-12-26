# Contributing

`rel` is written in [Blood](https://blood-lang.org).

## Build and test

You need Blood 0.0.23 and Clang 16 or later. The end-to-end tests also need `git`, `jq`, `node`, and Python 3.

```sh
blood pkg lock
blood check
blood test
blood build rel.main --release -o ./rel
python3 tests/e2e/run.py ./rel
```

The end-to-end tests replace `gh` and `npm` with the scripts in `tests/e2e/bin`. They never publish anything.

## Find your way around

| Path | Holds |
|---|---|
| `src/cli` | The commands and their arguments |
| `src/model` | Versions, notes, changelogs, and settings |
| `src/release` | The release steps |
| `recipes` | The official recipes, which other repositories use by package URL |
| `tools/build.sh` | The release build |
| `src/system` | Files, Git, and processes |
| `tests/unit` | Tests for `src/model` |
| `tests/e2e` | Tests that run the `rel` binary in real Git repositories |

## Describe your change

Add a note to every change that users notice, and commit it with the change:

```sh
./rel add "Fix the login"
```

## Release rel

`rel` releases itself. On an up-to-date `main`, with Blood on your `PATH` and `gh` signed in:

```sh
./rel release --dry-run
./rel release
```

`rel` uses its own `github.sh` recipe by package URL, pinned in `.rel/config.yml`. A change in `recipes` takes effect here, and in other repositories, when the pinned version changes.

The release publishes one binary, for the platform that you run it on. `tools/build.sh` names it `rel-linux-x86_64` or `rel-macos-arm64`, and refuses other platforms.

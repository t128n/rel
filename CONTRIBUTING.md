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
| `tools` | The scripts that the `release` workflow uses |
| `src/system` | Files, Git, and processes |
| `tests/unit` | Tests for `src/model` |
| `tests/e2e` | Tests that run the `rel` binary in real Git repositories |

## Describe your change

Add a note to every change that users notice, and commit it with the change:

```sh
./rel add "Fix the login"
```

## Release rel

`rel` releases itself in GitHub Actions. You merge two kinds of pull requests:

1. Merge your change, with its note, into `main`. `rel ci` opens or updates a pull request called `Release rel X.Y.Z`.
2. Merge that pull request. The `release` workflow tests the commit and builds the Linux and macOS binaries. Then the new `rel` tags the commit and publishes both.

If the workflow fails, fix the cause and re-run the failed jobs. If you re-run them more than 7 days later, re-run all jobs, because the binaries have expired.

`rel release` on your own machine stops before the tag, because one machine can't build both binaries.

`rel` uses its own recipes by package URL, pinned in `.rel/config.yml`. A change in `recipes` takes effect here, and in other repositories, when the pinned version changes.

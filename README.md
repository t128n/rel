# rel

Release tool. Notes in, releases out. Written in [Blood](https://blood-lang.org).

## Commands

| Command | Effect |
|---|---|
| `rel add "Fix the login"` | Add a note. `-f` feature, `-b` breaking, `-p PACKAGE` (repeatable) |
| `rel` | Show pending releases |
| `rel release [PACKAGE...]` | Prepare, build, tag, publish. `--yes`, `--dry-run` |
| `rel release api@1.3.0` | Publish a tagged release again |
| `rel ci` | Ship what's merged, update the release PR |

## Files

| Path | Holds |
|---|---|
| `<package>/.rel.yml` | One per package. The only required file |
| `.rel/config.yml` | Shared defaults |
| `.rel/recipes/<name>.sh` | Your [recipes](docs/recipes.md) |
| `.rel/*.md` | Pending notes |

| `.rel.yml` | Default |
|---|---|
| `version` | required |
| `name` | folder name; required at the top of the repo |
| `tag` | `<name>@`; `v` at the top of the repo |
| `version-files` | none. Updates the one `version` key, or lines marked `rel-version` |
| `build`, `artifacts`, `publish` | from `config.yml`; replaced, never merged |

```yaml
build: ./build.sh
artifacts: dist/*
publish: [github, npm]
pr: github-pr
```

## States

```mermaid
stateDiagram-v2
    [*] --> Pending: rel release
    [*] --> Prepared: release PR merged
    [*] --> Tagged: rel release api@1.3.0
    Pending --> Building: bump, changelog
    Prepared --> Building
    Tagged --> Building
    Building --> Built: build, artifacts
    Built --> Publishing: push commit and tags
    Publishing --> Released: recipes
```

| Failure | Result | Continue with |
|---|---|---|
| Before the push | Nothing pushed or published | `rel release`, or the next push in CI |
| In a recipe | Tagged, partly published | `rel release api@1.3.0`, or re-run the CI job |

## CI

```yaml
on:
  push:
    branches: [main]
concurrency: rel
permissions:
  contents: write
  pull-requests: write
jobs:
  rel:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: rel ci
        env:
          GH_TOKEN: ${{ github.token }}
```

- Install `rel` before `rel ci`. There is no prebuilt download.
- Enable Settings > Actions > General > "Allow GitHub Actions to create and approve pull requests".
- PRs opened with the default token don't start other workflows.

## Limits

- No prerelease versions.
- No automatic release of dependents.
- The release PR doesn't update lockfiles.
- Tested on Linux only.

## Build

Blood 0.0.23, Clang 16+. Tests also need `git`, `jq` and `node`.

```sh
blood pkg lock
blood test
blood build rel.main --release -o ./rel
python3 tests/e2e/run.py ./rel
```

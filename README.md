# rel

Small, safe releases: notes in, releases out. rel decides *when* each step of a release runs, and your own scripts decide *how*. Written in [Blood](https://blood-lang.org).

```sh
rel add "Fix the login"    # -f for a feature, -b for a breaking change
rel                        # what's pending
rel release                # bump, build, tag and publish
```

## Files

Only the first is required, and the first `rel add` makes it.

```text
api/.rel.yml            one per package
.rel/config.yml         shared defaults
.rel/recipes/deploy.sh  your own recipes
.rel/api-fix-login.md   pending notes, removed when they're released
```

```yaml
# api/.rel.yml
version: 1.2.3
version-files: [package.json]   # also write the version here
```

```yaml
# .rel/config.yml
build: ./build.sh               # a command, or a list of them
artifacts: dist/*               # files to hand to the recipes
publish: [github, npm]          # recipes, in order
pr: github-pr                   # opens the release PR
```

A package can set `build`, `artifacts` and `publish` itself. Its list then replaces the shared one. It can also set `name` (default: the folder's name) and `tag` (default: `name@`, or `v` for a package at the top of the repo, which always needs a `name`).

In a version file, rel changes the one line whose key is `version`. If that line has another key, mark it with a `rel-version` comment. rel stops if it finds no such line, or more than one.

## Words

| Name | What it is |
|---|---|
| Package | A folder with a `.rel.yml` |
| Note | The intent to release: one change, its type and a sentence for users |
| Type | `fix`, `feature` or `breaking`, which decides the next version |
| Plan | All pending notes turned into new versions; what `rel` shows |
| Release PR | The plan as a pull request |
| Changelog | The permanent history, written by rel |
| Release | One package at one version, such as `api@1.3.0` |
| Tag | Marks the commit of a release, and never moves |
| Artifact | A file made by the build |
| Recipe | A script that connects rel to a service; see [docs/recipes.md](docs/recipes.md) |

Before 1.0.0, a breaking change raises the minor version.

## How a release runs

1. **Prepare.** Use up the notes, raise the versions, write the changelogs.
2. **Build.** Run the build commands and collect the artifacts.
3. **Tag.** Push the release commit and all tags at once. Git takes all of them or none.
4. **Publish.** Run each recipe.

This happens in a temporary checkout of the pushed commit, so your own files aren't touched. It also means the build has to install its own dependencies.

- **If anything fails before the tag,** nothing was pushed or published.
- **If a recipe fails after it,** fix the problem and run `rel release api@1.3.0`. That builds the tag again and runs today's recipes, so a broken recipe can be fixed.

## With pull requests

Run `rel ci` on every push to main. It ships whatever a merged release PR prepared, then opens or updates the next one. **Merging the release PR is the decision to release.**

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
      # put rel on the PATH here; there's no prebuilt download yet
      - run: rel ci
        env:
          GH_TOKEN: ${{ github.token }}
```

- Allow this under Settings > Actions > General: "Allow GitHub Actions to create and approve pull requests".
- If a recipe fails, run the job again. If a build fails, push a fix.
- Pull requests opened with the default token don't start your other workflows. Use your own token or a GitHub App if you need that.

rel only ships versions it prepared itself, so adding it to an existing project doesn't release the current version.

## Limits

- No prerelease versions.
- No automatic release of packages that depend on a released one.
- The release PR doesn't run the build, so lockfiles that hold your own version aren't updated in it.
- Tested on Linux only.

## Build it

Needs Blood 0.0.23 and Clang 16 or newer. Running rel needs `git`; the `github` recipes need a signed-in `gh`, and `npm` needs `npm` and `node`.

```sh
blood pkg lock
blood test
blood build rel.main --release -o ./rel
python3 test/e2e.py ./rel      # needs jq and node; uses stand-ins for gh and npm
```

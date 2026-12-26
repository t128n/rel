# Recipes

A recipe is a shell script that connects rel to one service. `publish: [deploy]` runs `.rel/recipes/deploy.sh`. If that file doesn't exist, rel looks for a built-in recipe: `github`, `npm` or `github-pr`. Your own file wins over a built-in one with the same name.

## What a publish recipe gets

It runs with `sh`, in the package's folder, at the tagged commit, after the build.

| Variable | Example |
|---|---|
| `REL_PACKAGE` | `api` |
| `REL_VERSION` | `1.3.0` |
| `REL_TAG` | `api@1.3.0` |
| `REL_NOTES` | A file with this release's changelog entry |
| `REL_ARTIFACTS` | A folder with the artifacts; empty if there are none |

Build commands get the same variables. Tokens come from your own environment.

## What rel expects

1. **Exit 0 means it's live.** Anything else means it failed, and rel stops there.
2. **Running it twice is safe.** If the version is already out, exit 0.
3. **It doesn't change the repo.** Only rel commits and tags.

```sh
# .rel/recipes/docker.sh
set -eu
docker build -t "me/$REL_PACKAGE:$REL_VERSION" .
docker push "me/$REL_PACKAGE:$REL_VERSION"
```

## The PR recipe

`pr: github-pr` in `.rel/config.yml` names the recipe that opens or updates the release PR. It runs at the top of the repo, after rel has pushed the branch.

| Variable | What it is |
|---|---|
| `REL_BRANCH` | The branch to merge, `rel/release` |
| `REL_BASE` | The branch to merge into |
| `REL_TITLE` | The title |
| `REL_BODY` | A file with the text |

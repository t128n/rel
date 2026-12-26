# Recipes

`publish: [deploy]` runs `.rel/recipes/deploy.sh`, else the built-in `deploy`. Built in: `github`, `npm`, `github-pr`.

## Contract

1. Exit 0 means live. Anything else stops the release.
2. Running twice is safe.
3. The repo is not changed.

## `publish`

Runs with `sh` in the package folder, at the tagged commit, after the build. Build commands get the same variables.

| Variable | Value |
|---|---|
| `REL_PACKAGE` | `api` |
| `REL_VERSION` | `1.3.0` |
| `REL_TAG` | `api@1.3.0` |
| `REL_NOTES` | File with the changelog entry |
| `REL_ARTIFACTS` | Folder with the artifacts |

```sh
set -eu
docker build -t "me/$REL_PACKAGE:$REL_VERSION" .
docker push "me/$REL_PACKAGE:$REL_VERSION"
```

## `pr`

Runs at the top of the repo, after the branch is pushed.

| Variable | Value |
|---|---|
| `REL_BRANCH` | `rel/release` |
| `REL_BASE` | Branch to merge into |
| `REL_TITLE` | Title |
| `REL_BODY` | File with the text |

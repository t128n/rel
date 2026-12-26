# Write a recipe

A recipe is a shell script that publishes a release. `rel` includes `github`, `npm`, and `github-pr`. Write your own to publish anywhere else.

1. Create `.rel/recipes/docker.sh`:

	```sh
	set -eu
	docker build -t "me/$REL_PACKAGE:$REL_VERSION" .
	docker push "me/$REL_PACKAGE:$REL_VERSION"
	```

2. Name the recipe in `.rel.yml` or `.rel/config.yml`:

	```yaml
	publish: docker
	```

3. Commit and push both files, then run `rel release`.

A recipe of yours with the same name as an included recipe replaces it.

## Rules

- Exit with 0 only when the release is live. Any other exit code stops the release.
- Make the script safe to run twice. `rel` runs it again when you retry a release.
- Don't change files that Git tracks.

## Publish recipes

`rel` runs the script with `sh` in the package folder, at the tagged commit, after the build. Build commands get the same variables.

| Variable | Example or meaning |
|---|---|
| `REL_PACKAGE` | `api` |
| `REL_VERSION` | `1.3.0` |
| `REL_TAG` | `api@1.3.0` |
| `REL_NOTES` | The path of a file with the changelog entry |
| `REL_ARTIFACTS` | The path of a folder with the artifacts |

## Pull request recipes

The recipe in the `pr` setting opens or updates the release pull request. `rel ci` runs it at the top of the repository, after it pushes the branch.

| Variable | Example or meaning |
|---|---|
| `REL_BRANCH` | `rel/release` |
| `REL_BASE` | The branch to merge into |
| `REL_TITLE` | The title of the pull request |
| `REL_BODY` | The path of a file with the description |

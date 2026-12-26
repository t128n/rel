# Recipes

A recipe is a shell script that publishes a release. `rel` has none built in. You use one from a GitHub repository, or write your own.

## Use an official recipe

The official recipes are in the [`recipes`](../recipes) folder of `t128n/rel`. Name one by its [package URL](https://packageurl.org):

```yaml
publish: pkg:github/t128n/rel@v0.1.0#recipes/github.sh
```

| Recipe | Setting | Effect |
|---|---|---|
| [`github.sh`](../recipes/github.sh) | `publish` | Creates a GitHub release with the artifacts. Needs `gh` |
| [`npm.sh`](../recipes/npm.sh) | `publish` | Runs `npm publish`. Needs `node` and `npm` |
| [`github-pr.sh`](../recipes/github-pr.sh) | `pr` | Opens or updates the release pull request. Needs `gh` |

## Use a recipe from another repository

Any GitHub repository can hold recipes:

```yaml
publish: pkg:github/OWNER/REPO@VERSION#path/to/recipe.sh
```

`rel` fetches the file with `git` for every release, before the build. For a private repository, `git` must be able to read it over HTTPS.

A recipe runs with your credentials, so read it before you use it. `VERSION` is a tag or a full commit hash. The owner of a repository can move a tag, but a commit hash always names the same file. Use a commit hash for a repository that you don't control.

## Write your own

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

To share a recipe between repositories, commit it to one of them, tag it, and use its package URL.

### Rules

- Exit with 0 only when the release is live. Any other exit code stops the release.
- Make the script safe to run twice. `rel` runs it again when you retry a release.
- Don't change files that Git tracks.

### Publish recipes

`rel` runs the script with `sh` in the package folder, at the tagged commit, after the build. Build commands get the same variables.

| Variable | Example or meaning |
|---|---|
| `REL_PACKAGE` | `api` |
| `REL_VERSION` | `1.3.0` |
| `REL_TAG` | `api@1.3.0` |
| `REL_NOTES` | The path of a file with the changelog entry |
| `REL_ARTIFACTS` | The path of a folder with the artifacts |

### Pull request recipes

The recipe in the `pr` setting opens or updates the release pull request. `rel ci` runs it at the top of the repository, after it pushes the branch.

| Variable | Example or meaning |
|---|---|
| `REL_BRANCH` | `rel/release` |
| `REL_BASE` | The branch to merge into |
| `REL_TITLE` | The title of the pull request |
| `REL_BODY` | The path of a file with the description |

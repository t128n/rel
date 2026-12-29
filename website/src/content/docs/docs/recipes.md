---
title: Publish with recipes
description: Use the official recipes for GitHub and npm, or write your own shell script.
---

A recipe is a shell script that publishes a release. `rel` has none built in. You use one from a Git repository, or write your own.

## Use an official recipe

The official recipes are in the [`recipes`](https://github.com/t128n/rel/tree/main/recipes) folder of `t128n/rel`. Name one by its [package URL](https://packageurl.org):

```yaml
publish: pkg:git/github.com/t128n/rel@0.2.0#recipes/github.sh
```

| Recipe | Setting | Effect |
|---|---|---|
| [`github.sh`](https://github.com/t128n/rel/blob/main/recipes/github.sh) | `publish` | Creates a GitHub release with the artifacts, and marks [prereleases](prereleases.md). Needs `gh` |
| [`npm.sh`](https://github.com/t128n/rel/blob/main/recipes/npm.sh) | `publish` | Runs `npm publish`. A prerelease gets its name as the npm tag. Needs `node` and `npm` |
| [`github-pr.sh`](https://github.com/t128n/rel/blob/main/recipes/github-pr.sh) | `pr` | Opens or updates the release pull request. Needs `gh` |

The two GitHub recipes publish to the repository of your `origin` remote if `gh` is signed in to its host. Otherwise `gh` chooses. Set `GH_HOST` or `GH_REPO` to choose another host or repository. `gh` can't upload files with `#` in the name.

### The latest release on GitHub

GitHub shows one release of a repository as the latest. With `github.sh`, only one package can get that place, and only with its newest stable version. It is the package at the top of the repository, or the only package. To choose another one, name it in `.rel/config.yml`:

```yaml
latest: api
```

If you have several packages, none at the top, and no `latest`, then no release becomes the latest. This needs `github.sh` from version `0.3.0` or later. Older versions leave the choice to GitHub.

## Use a recipe from another repository

Any Git repository that you can reach over HTTPS can hold recipes. The package URL starts with the host:

| Host | Example |
|---|---|
| github.com, which includes GitHub Enterprise Cloud | `pkg:git/github.com/acme/recipes@v1#deploy.sh` |
| GitHub Enterprise Cloud with data residency | `pkg:git/acme.ghe.com/platform/recipes@v1#deploy.sh` |
| GitHub Enterprise Server | `pkg:git/github.acme.com/platform/recipes@v1#deploy.sh` |
| GitLab | `pkg:git/gitlab.com/acme/tools/recipes@v1#deploy.sh` |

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

`rel` runs the script with `sh` in the package folder, at the tagged commit, after the build. On Windows, that is the `sh` from Git for Windows. Build commands get the same variables, but `rel` fills the `REL_ARTIFACTS` folder only after the build.

| Variable | Example or meaning |
|---|---|
| `REL_PACKAGE` | `api` |
| `REL_VERSION` | `1.3.0` |
| `REL_TAG` | `api@1.3.0` |
| `REL_PRERELEASE` | `beta` for `1.3.0-beta.0`. Empty for a stable release |
| `REL_LATEST` | `true` if this can be the latest release of the repository, otherwise `false`. Build commands get it too |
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

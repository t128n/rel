# rel

<!-- rel 0.2.1 -->
## 0.2.1

### Fixes

- Clean up when you stop a release with Ctrl-C or the checkout fails. A release that you stop during the build is never tagged. ([#12](https://github.com/t128n/rel/pull/12))
- Commit only the versions, changelogs, and notes that `rel` changed. A local release also committed tracked files that the build changed. ([#12](https://github.com/t128n/rel/pull/12))
- Keep `rel add` from writing a note for another package with the same folder name, and accept folder names such as `@me`. ([#12](https://github.com/t128n/rel/pull/12))
- Print `rel --version` and `rel --help` to standard output. ([#12](https://github.com/t128n/rel/pull/12))
- Publish to the repository of `origin` when a clone also has an `upstream` remote. `github.sh` also attaches files that start with a dot. ([#12](https://github.com/t128n/rel/pull/12))
- Read changelogs with headings such as `## [1.2.0] - 2026-01-01` or `# [1.2.0]`, and keep Windows line endings. ([#12](https://github.com/t128n/rel/pull/12))
- Remove the release pull request when you delete the last pending note. Merging it used to release the deleted note. ([#12](https://github.com/t128n/rel/pull/12))
- Say whether the tag exists when a build fails, and name every release that is left to retry. A retry also works after the package folder has moved. ([#12](https://github.com/t128n/rel/pull/12))
- Stop `rel ci` when the next version already has a tag, or when Git doesn't allow the tag. `rel` used to open a pull request for it, and then never released it. ([#12](https://github.com/t128n/rel/pull/12))
- Stop when a setting has a shape that `rel` can't use. A build step such as `- echo "Check: tests"` was left out without a message, and the release was tagged without it. Put quotes around the whole step. ([#12](https://github.com/t128n/rel/pull/12))
- Update version files that several packages share, and every version on a line marked with `rel-version`. ([#12](https://github.com/t128n/rel/pull/12))

[Compare with 0.2.0](https://github.com/t128n/rel/compare/rel@0.2.0...rel@0.2.1)

## 0.2.0

### Breaking changes

- Name every tag after the package, such as `test@0.0.4`. A package at the top of the repository used to get `v0.0.4`. Its old tags still count as released. To keep the old form, set `tag: v` in `.rel.yml`. ([#7](https://github.com/t128n/rel/pull/7))

### Features

- Make the release pull request easier to review. It starts with a table of the packages and versions, and says where to edit an entry. ([#7](https://github.com/t128n/rel/pull/7))
- Link every entry in release notes to its pull request, and every release to a comparison with the last one. In CI, check out the full history with `fetch-depth: 0` to get the pull request links. ([#7](https://github.com/t128n/rel/pull/7))
- Make prereleases of a single package. `rel pre beta -p api` starts versions like `api@0.0.4-beta.0`, and `rel pre exit -p api` goes back to stable. The stable release lists everything that changed since the last one.

  Use the official recipes from `0.2.0`. They mark the GitHub release as a prerelease and publish to an npm tag like `beta`. ([#7](https://github.com/t128n/rel/pull/7))
- Write a recipe version without the package name. `pkg:git/github.com/t128n/rel@0.2.0#recipes/github.sh` finds the tag `rel@0.2.0`. ([#7](https://github.com/t128n/rel/pull/7))

### Fixes

- Fix release files that were named after the wrong platform. For a short time, `rel-linux-x86_64` in 0.1.0 was the macOS program. If yours doesn't start, download it again. ([#3](https://github.com/t128n/rel/pull/3))
- Say what went wrong when `rel release` can't update your local branch after a release, instead of only telling you to run `git pull`. ([#6](https://github.com/t128n/rel/pull/6))

[Compare with 0.1.0](https://github.com/t128n/rel/compare/v0.1.0...rel@0.2.0)

## 0.1.0

### Features

- First release of rel


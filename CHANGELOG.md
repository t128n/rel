# rel

<!-- rel 0.4.1 -->
## 0.4.1

### Fixes

- Commit as `github-actions[bot]` in GitHub Actions when Git has no identity. The author was `rel@localhost` before. ([#26](https://github.com/t128n/rel/pull/26))

[Compare with 0.4.0](https://github.com/t128n/rel/compare/rel@0.4.0...rel@0.4.1)

## 0.4.0

### Breaking changes

- Only count a tag as a release if it has the form that `tag` names. A package at the top of the repository no longer treats tags like `v1.2.0` as its own. `rel add` now sets it when it makes the first `.rel.yml` from `v` tags.

  Upgrade: If the newest release of such a package has a `v` tag, first set `tag: v` in its `.rel.yml`. ([#23](https://github.com/t128n/rel/pull/23))

### Features

- Find packages that changed without a note with `rel check BASE`, such as `rel check origin/main` in a pull request. For a change that nobody notices, add a note of the new type `none`. ([#25](https://github.com/t128n/rel/pull/25))
- Say how to upgrade with `rel add -b "TEXT" -u "TEXT"`. `rel check` now reports breaking notes that have no line starting with `Upgrade:`. ([#25](https://github.com/t128n/rel/pull/25))
- Teach a coding agent to write notes with the skill `rel-notes`. ([#25](https://github.com/t128n/rel/pull/25))

[Compare with 0.3.0](https://github.com/t128n/rel/compare/rel@0.3.0...rel@0.4.0)

## 0.3.0

### Features

- Write notes with several lines through `rel add -`, or run `rel add` without a text and answer its questions. ([#17](https://github.com/t128n/rel/pull/17))
- Add your own types of changes, such as `performance` or `chore`, with `types` in `.rel/config.yml` and `rel add -t`. A type can have its own heading in the changelog, and it can wait for another change instead of causing a release. ([#17](https://github.com/t128n/rel/pull/17))
- Print a changelog entry with `rel changelog`. ([#17](https://github.com/t128n/rel/pull/17))
- Check pull requests with `rel check`. It finds notes, settings, version files, and recipes that would stop the next release, and needs no network. ([#17](https://github.com/t128n/rel/pull/17))
- Read the plan from a script with `rel --json`, and the plan of any commit, branch, or tag with `--rev`. ([#17](https://github.com/t128n/rel/pull/17))
- Keep the "Latest" label on GitHub for the main package. Set `latest` in `.rel/config.yml` to choose it.

  This needs `github.sh` from `0.3.0`. In a repository with several packages, none at the top, and no `latest`, no release gets the label. ([#17](https://github.com/t128n/rel/pull/17))
- Run `rel` on Linux with ARM64. ([#17](https://github.com/t128n/rel/pull/17))
- Update lockfiles and other generated files in a release. Commands in `prepare` run after the version changes, and what they change becomes part of the release commit or pull request. ([#17](https://github.com/t128n/rel/pull/17))
- Update versions and changelogs without a release with `rel prepare`, for workflows where you commit them yourself. ([#17](https://github.com/t128n/rel/pull/17))
- Open one release pull request for each package with `pr-mode: separate`. ([#17](https://github.com/t128n/rel/pull/17))
- Pick one of several versions in a JSON, YAML, or TOML file, such as `pyproject.toml#project.version` in `version-files`. ([#17](https://github.com/t128n/rel/pull/17))
- Run `rel` on Windows with x86-64. Build commands and recipes run in the `sh` that comes with Git for Windows. ([#17](https://github.com/t128n/rel/pull/17))

[Compare with 0.2.1](https://github.com/t128n/rel/compare/rel@0.2.1...rel@0.3.0)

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


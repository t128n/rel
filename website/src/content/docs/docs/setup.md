---
title: Set up your project
description: Add rel to an existing repository, with a build, files to publish, and several packages.
---

These steps add `rel` to an existing repository. If you haven't used `rel` before, [make a practice release](getting-started.md) first.

## Add the first package

Run `rel add` in the folder of the package:

```sh
cd api
rel add "Fix the login"
```

`rel` creates `api/.rel.yml`. It takes the starting version from the newest matching tag, such as `api@1.2.0`. For a package at the top of the repository, it also reads tags like `v1.2.0`. Without a matching tag it starts from `0.0.0`. If that is wrong, edit `version` in `.rel.yml` before you commit.

## Keep other files on the same version

List the files that also contain the version:

```yaml
version: 1.2.0
version-files: package.json
```

`rel` updates the one line that sets a `version` key. If the version is on another line, put a `rel-version` comment on that line. `rel` then updates every copy of the version on it:

```python
VERSION = "1.2.0"  # rel-version
```

The file must already contain the current version. Otherwise the release stops before it changes anything.

## Build and publish

Put the settings that all packages share in `.rel/config.yml`:

```yaml
build: ./build.sh
artifacts: dist/*
publish:
  - pkg:git/github.com/t128n/rel@0.2.0#recipes/github.sh
  - pkg:git/github.com/t128n/rel@0.2.0#recipes/npm.sh
```

- `build` runs in the package folder. Use a list for several commands. Put quotes around a command that contains a colon and a space.
- `artifacts` names the files to publish. Paths start from the package folder. Every pattern must match at least one file, and everything it matches must be a file that isn't empty. A subfolder stops the release.
- `publish` names the [recipes](recipes.md) to run. The official `github.sh` creates a GitHub release with the artifacts attached. The official `npm.sh` runs `npm publish`.

If one package differs, set the same key in its `.rel.yml`. The package value replaces the shared value. The two are never merged.

## Work with several packages

Add each further package by naming its folder with `-p`. `rel` creates its `.rel.yml`:

```sh
rel add -p web "New layout"
```

One note can cover several packages, by package name or folder:

```sh
rel add -p api -p web "Fix the login"
```

`rel release api` releases only `api`. A note that `api` and `web` share stays pending for `web`.

## Release

Commit and push your changes. Then check the plan and release:

```sh
rel release --dry-run
rel release
```

To release by merging a pull request instead, [set up CI](ci.md). To try a version before everyone gets it, [make a prerelease](prereleases.md).

---
title: Commands and settings
description: Every command, option, file and setting of rel.
---

## Commands

| Command | Effect |
|---|---|
| `rel` | Shows each package, its version, and its pending notes |
| `rel add "TEXT"` | Adds a note for the package in the current folder |
| `rel release` | Releases everything that is pending |
| `rel release PACKAGE...` | Releases only these packages |
| `rel release TAG...` | Builds and publishes existing tags again |
| `rel pre NAME` | Starts [prereleases](prereleases.md), such as `rel pre beta`, for the package in the current folder |
| `rel pre exit` | Goes back to stable releases |
| `rel ci` | Releases what was merged, then updates the release pull request |
| `rel --help` | Shows the help |
| `rel --version` | Shows the version of `rel` |

### Options

| Option | With | Effect |
|---|---|---|
| `-f` | `add` | Marks the note as a feature |
| `-b` | `add` | Marks the note as a breaking change |
| `-p PACKAGE` | `add`, `pre` | Names a package or its folder. Repeat it for several packages |
| `-y`, `--yes` | `release` | Releases without a prompt. Required when there is no terminal |
| `--dry-run` | `release` | Shows the plan and stops |

A note without `-f` or `-b` is a fix.

## Version changes

The largest change among the pending notes decides the next version.

| Change | From `1.2.3` | From `0.2.3` |
|---|---|---|
| fix | `1.2.4` | `0.2.4` |
| feature | `1.3.0` | `0.3.0` |
| breaking | `2.0.0` | `0.3.0` |

## Tags

Every tag is the package name, `@`, and the version, such as `api@1.3.0` or `api@1.3.0-beta.0`. This is the same for a package at the top of the repository.

If such a package already has tags like `v1.2.0`, `rel` still counts those versions as released. New releases get the new form. Some tools, such as Go modules, need `v1.2.0`. For those, set `tag: v`.

## Files

| Path | Holds |
|---|---|
| `<package>/.rel.yml` | The settings of one package. The only required file |
| `<package>/CHANGELOG.md` | The changelog. `rel` creates and updates it |
| `.rel/config.yml` | The settings that all packages share |
| `.rel/*.md` | Pending [notes](notes.md) |
| `.rel/recipes/<name>.sh` | Your own [recipes](recipes.md#write-your-own) |

## `.rel.yml`

| Setting | Default | Meaning |
|---|---|---|
| `version` | required | The current version. `rel` updates it |
| `name` | the folder name | The package name. Required at the top of the repository |
| `prerelease` | none | The name of the current [prereleases](prereleases.md), such as `beta`. `rel pre` sets it |
| `tag` | `<name>@` | The text before the version in a [tag](#tags) |
| `version-files` | none | Other files that contain the version, relative to the package folder |
| `build` | from `config.yml` | Commands to run in the package folder |
| `artifacts` | from `config.yml` | Files to publish, as paths or shell patterns |
| `publish` | from `config.yml` | [Recipes](recipes.md) to run, in order |

## `.rel/config.yml`

| Setting | Default | Meaning |
|---|---|---|
| `build` | none | Shared default for `build` |
| `artifacts` | none | Shared default for `artifacts` |
| `publish` | none | Shared default for `publish` |
| `pr` | none | The [recipe](recipes.md) that opens the release pull request |
| `repository` | from `origin` | The web address that [links](notes.md#links) in release notes start with |

`version-files`, `build`, `artifacts`, and `publish` take one value or a list. A value in `.rel.yml` replaces the shared value.

## Recipe references

`publish` and `pr` name a recipe in one of two forms:

| Form | Runs |
|---|---|
| `NAME` | `.rel/recipes/NAME.sh` in your repository |
| `pkg:git/HOST/REPO@VERSION#FILE` | `FILE` from the Git repository at `https://HOST/REPO` |

The second form is a [package URL](https://packageurl.org) of the type `git`. `HOST` can include a port. `VERSION` is a tag or a full commit hash, and it is required. If there is no tag `0.2.0`, `rel` looks for one that starts with the name of the repository, such as `rel@0.2.0`. Write `@` in a tag as `%40`. Qualifiers (`?key=value`) and other package types aren't supported.

## Note files

A note is a Markdown file in `.rel/`. Its header names each package and the kind of change: `fix`, `feature`, or `breaking`. [Write notes](notes.md) shows an example.

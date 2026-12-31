---
title: Commands and settings
description: Every command, option, file and setting of rel.
---

## Commands

| Command | Effect |
|---|---|
| `rel` | Shows each package, its version, and its pending notes |
| `rel add "TEXT"` | Adds a note for the package in the current folder |
| `rel add` | Asks for the type of change and the text |
| `rel add -` | Takes the text from standard input. It can have several lines |
| `rel check` | Finds problems that would stop the next release. Changes nothing and needs no network |
| `rel check BASE` | Also finds packages that [changed without a note](#packages-without-a-note) since the branch or commit `BASE` |
| `rel prepare [PACKAGE...]` | Updates versions and changelogs in the working folder, and nothing else |
| `rel release` | Releases everything that is pending |
| `rel release PACKAGE...` | Releases only these packages |
| `rel release TAG...` | Builds and publishes existing tags again |
| `rel changelog [PACKAGE or TAG]` | Prints a changelog entry: the newest one of a package, or the one of a tag |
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
| `-t TYPE`, `--type TYPE` | `add` | Marks the note as another [type of change](#types-of-changes) |
| `-u TEXT`, `--upgrade TEXT` | `add` | Adds a paragraph that says [how to upgrade](notes.md#say-how-to-upgrade) |
| `-p PACKAGE` | `add`, `pre` | Names a package or its folder. Repeat it for several packages |
| `-y`, `--yes` | `release` | Releases without a prompt. Required when there is no terminal |
| `--dry-run` | `release` | Shows the plan and stops |
| `--json` | `rel` | Prints the packages, notes and next versions [as JSON](#json) |
| `--rev REV` | `rel` | Reads a commit, branch or tag instead of the working folder |

A note without `-f`, `-b` or `-t` is a fix.

### Packages without a note

`rel check BASE` compares the last commit with the point where it branched off from `BASE`:

- A file belongs to the package in the nearest folder above it. `.rel.yml` and the files in `.rel/` don't count.
- A package needs a note that was added or edited since then. The type `none` is enough.
- The versions and changelogs that `rel` changes for a release don't count, so the release pull request passes. If a package in it has `prepare` commands, `rel` can't tell what they changed, and doesn't look for missing notes at all.

### JSON

`rel --json` prints one object. `next` is `null` if nothing causes a release:

```json
{"packages":[{"name":"api","path":"services/api","version":"1.2.3","prerelease":null,"next":{"version":"1.3.0","tag":"api@1.3.0"},"notes":[{"type":"feature","text":"Add search"}]}]}
```

## Version changes

The largest change among the pending notes decides the next version.

| Change | From `1.2.3` | From `0.2.3` |
|---|---|---|
| fix | `1.2.4` | `0.2.4` |
| feature | `1.3.0` | `0.3.0` |
| breaking | `2.0.0` | `0.3.0` |

## Types of changes

`fix`, `feature`, `breaking` and `none` are built in. `none` is for [changes that nobody notices](notes.md#changes-that-nobody-notices). Add your own in `.rel/config.yml`:

```yaml
types:
  performance:
    bump: fix
    section: Performance
  chore:
    bump: none
```

| Setting | Default | Meaning |
|---|---|---|
| `bump` | `none` | How far it raises the version: like a `breaking` change, a `feature`, a `fix`, or `none` |
| `section` | none | The heading in the changelog. Without one, the note doesn't appear there |

A name has lowercase letters, digits and dashes. Your headings come after the built-in ones, in alphabetical order.

Notes with `bump: none` don't cause a release. They wait until another note does, and then they are released with it.

## Tags

Every tag is the package name, `@`, and the version, such as `api@1.3.0` or `api@1.3.0-beta.0`. This is the same for a package at the top of the repository.

Some tools, such as Go modules, need tags like `v1.2.0`. For those, set `tag: v`. `rel add` sets it for you when it makes the first `.rel.yml` in a repository whose tags have that form.

`rel` only counts a version as released if its tag has the form that `tag` names.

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
| `version-files` | none | Other files that contain the version, relative to the package folder. `FILE#KEY` picks [one key](setup.md#keep-other-files-on-the-same-version) |
| `prepare` | from `config.yml` | Commands to run after `rel` updated the versions. What they change is [part of the release](setup.md#update-a-lockfile) |
| `build` | from `config.yml` | Commands to run in the package folder |
| `artifacts` | from `config.yml` | Files to publish, as paths or shell patterns |
| `publish` | from `config.yml` | [Recipes](recipes.md) to run, in order |

## `.rel/config.yml`

| Setting | Default | Meaning |
|---|---|---|
| `prepare` | none | Shared default for `prepare` |
| `build` | none | Shared default for `build` |
| `artifacts` | none | Shared default for `artifacts` |
| `publish` | none | Shared default for `publish` |
| `pr` | none | The [recipe](recipes.md) that opens the release pull request |
| `pr-mode` | `combined` | `separate` opens [one pull request for each package](ci.md#one-pull-request-for-each-package) |
| `latest` | the main package | The package whose releases can be [the latest on GitHub](recipes.md#the-latest-release-on-github) |
| `types` | none | Your own [types of changes](#types-of-changes) |
| `repository` | from `origin` | The web address that [links](notes.md#links) in release notes start with |

`version-files`, `prepare`, `build`, `artifacts`, and `publish` take one value or a list. A value in `.rel.yml` replaces the shared value.

## Recipe references

`publish` and `pr` name a recipe in one of two forms:

| Form | Runs |
|---|---|
| `NAME` | `.rel/recipes/NAME.sh` in your repository |
| `pkg:git/HOST/REPO@VERSION#FILE` | `FILE` from the Git repository at `https://HOST/REPO` |

The second form is a [package URL](https://packageurl.org) of the type `git`. `HOST` can include a port. `VERSION` is a tag or a full commit hash, and it is required. If there is no tag `0.2.0`, `rel` looks for one that starts with the name of the repository, such as `rel@0.2.0`. Write `@` in a tag as `%40`. Qualifiers (`?key=value`) and other package types aren't supported.

## Note files

A note is a Markdown file in `.rel/`. Its header names each package and the kind of change: `fix`, `feature`, `breaking`, `none`, or [your own](#types-of-changes). [Write notes](notes.md) shows an example.

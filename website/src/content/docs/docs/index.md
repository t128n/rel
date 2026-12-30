---
title: What rel does
description: rel releases software from Git. Write a note with each change, and rel works out the rest.
---

`rel` is a command-line tool that releases software from Git. You write a short note with each change. When you release, `rel` works out the next version from the notes, updates the changelog, builds, tags, and publishes. It works for one package or many in the same repository.

```console
$ rel add -f "Say hello"
noted a feature for hello in .rel/hello-say-hello.md

$ rel
hello  0.0.0 -> 0.1.0
  feature   Say hello

release with `rel release`
```

## Start here

1. [Install `rel`](install.md).
2. [Make your first release](getting-started.md) in a practice repository. Nothing leaves your machine.
3. [Set up your own project](setup.md) with a build, artifacts, publishing, and several packages.
4. [Release from CI](ci.md) by merging a pull request.

## Words used in these docs

| Word | Meaning |
|---|---|
| Package | A folder with a `.rel.yml` file. It has its own version, changelog, and releases |
| Note | A small file in `.rel/` that describes one change |
| Pending | Noted, but not released yet |
| Release | A new version of a package, with a Git tag and a changelog entry |
| Recipe | A shell script that publishes a release, for example to GitHub or npm |

## Limits

- `rel` is before version 1.0. A new minor version, such as `0.3.0`, can contain breaking changes.
- Releasing a package doesn't release the packages that depend on it.
- `rel` updates a lockfile only if you [tell it how](setup.md#update-a-lockfile).
- The end-to-end tests run on Linux and Windows, but not on macOS. There, only the unit tests run, before each release.

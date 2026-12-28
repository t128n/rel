---
title: Make prereleases
description: Publish beta versions of one package while the others stay stable.
---

A prerelease lets some people try a version before everyone gets it. Each package decides for itself. `api` can make betas while `web` stays stable.

## Start

Run `rel pre` with a name, then commit the change:

```console
$ rel pre beta -p api
api makes beta releases now
```

This adds `prerelease: beta` to `api/.rel.yml`. The name can be any two or more lowercase letters except `latest` and `exit`. Common names are `alpha`, `beta`, and `rc`.

## Release

Add notes and release as usual, with `rel release` or the [release pull request](ci.md). From `0.0.3`, a fix gives:

| You do | Version |
|---|---|
| Release a fix | `0.0.4-beta.0` |
| Release another fix | `0.0.4-beta.1` |
| Release a feature | `0.1.0-beta.0` |
| Run `rel pre rc`, then release | `0.1.0-rc.0` |
| Run `rel pre exit`, then release | `0.1.0` |

The number at the end counts up while the version in front of it is large enough for the pending notes. When you change the name or go back to stable, you can release without a new note.

A version never goes backwards. After `rc` you can't return to `beta` for the same version, because `beta` sorts before `rc`.

## Go back to stable

```console
$ rel pre exit -p api
api makes stable releases now
```

Commit and release. The changelog entry of the stable version lists every change since the last stable version, so nobody has to read the prereleases.

## Where prereleases go

- On GitHub, the release is marked as a prerelease. It never becomes the latest release.
- On npm, the version gets its name as the tag. People install it with `npm install api@beta`. `npm install api` still gives them the stable version.

This needs the official recipes from version `0.2.0` or later. The recipes from `v0.1.0` publish a prerelease like a stable release. Your own recipes can read [`REL_PRERELEASE`](recipes.md#publish-recipes).

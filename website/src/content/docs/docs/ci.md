---
title: Release from CI
description: Let GitHub Actions keep a release pull request open, and release by merging it.
---

With `rel ci`, GitHub Actions keeps a release pull request open. You release by merging it.

1. You merge a change with a note into `main`.
2. `rel ci` opens or updates the pull request from the branch `rel/release`. It contains the new versions and changelogs.
3. You merge that pull request.
4. `rel ci` builds, tags, and publishes.

## Set it up

1. Commit and push at least one [package](setup.md) to `main`.

2. Turn on the release pull request in `.rel/config.yml`:

	```yaml
	pr: pkg:git/github.com/t128n/rel@0.2.0#recipes/github-pr.sh
	```

3. In the repository on GitHub, open **Settings > Actions > General**. Select **Allow GitHub Actions to create and approve pull requests**.

4. Add `.github/workflows/release.yml`:

	```yaml
	name: release
	on:
	  push:
	    branches: [main]
	concurrency: rel
	permissions:
	  contents: write
	  pull-requests: write
	jobs:
	  release:
	    runs-on: ubuntu-latest
	    steps:
	      - uses: actions/checkout@v4
	        with:
	          fetch-depth: 0
	      - name: Install rel
	        run: |
	          mkdir -p "$HOME/.local/bin"
	          gh release download --repo t128n/rel --pattern rel-linux-x86_64 --output "$HOME/.local/bin/rel"
	          chmod +x "$HOME/.local/bin/rel"
	          echo "$HOME/.local/bin" >> "$GITHUB_PATH"
	        env:
	          GH_TOKEN: ${{ github.token }}
	      - run: rel ci
	        env:
	          GH_TOKEN: ${{ github.token }}
	```

Add a step that installs whatever your build needs before `rel ci`. For the official `npm.sh` recipe, also sign in to npm in that job.

## One pull request for each package

With several packages, you can release each one by merging its own pull request:

```yaml
pr-mode: separate
```

`rel ci` then uses a branch for each package, such as `rel/release-api`. If packages share a lockfile or a version file, stay with one pull request, because separate ones would conflict.

## Check pull requests

`rel check` finds mistakes before you merge them: notes and settings that `rel` can't read, version files that don't contain the current version, missing recipes in `.rel/recipes`, and breaking notes that don't say [how to upgrade](notes.md#say-how-to-upgrade). It needs no token:

```yaml
name: check
on: pull_request
permissions:
  contents: read
jobs:
  rel:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: |
          gh release download --repo t128n/rel --pattern rel-linux-x86_64 --output rel
          chmod +x rel
          ./rel check
        env:
          GH_TOKEN: ${{ github.token }}
```

It doesn't fetch recipes from other repositories or look at existing tags. `rel ci` and `rel release` do that.

### Require notes

A change without a note is missing from the changelog. To find it in the pull request, give `rel check` the branch to compare with, and fetch the full history:

```yaml
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - run: |
          gh release download --repo t128n/rel --pattern rel-linux-x86_64 --output rel
          chmod +x rel
          ./rel check "origin/$GITHUB_BASE_REF"
        env:
          GH_TOKEN: ${{ github.token }}
```

The check then fails if a [package changed without a note](reference.md#packages-without-a-note). For a change that users won't notice, add one with `rel add -t none "Rename a test"`.

## Good to know

- To change the text of a release, edit the notes in `.rel/` on `main`. `rel` overwrites its release branches each time. If you delete the last note, `rel` removes the branch, which closes the pull request.
- Run `rel ci` on one branch only. Two branches would overwrite each other's release branches.
- `fetch-depth: 0` gives `rel` the full history. Without it, the release notes don't [link to pull requests](notes.md#links).
- Pull requests that the default token opens don't start other workflows. If your release pull request needs checks, give `rel ci` a token from a GitHub App or a personal access token.
- On GitHub Enterprise Server, `gh` reads its token from `GH_ENTERPRISE_TOKEN` instead of `GH_TOKEN`. Use that name for the `rel ci` step.
- If a job fails, see [Fix a failed release](troubleshooting.md).

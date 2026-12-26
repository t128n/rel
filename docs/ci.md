# Release from CI

With `rel ci`, GitHub Actions keeps a release pull request open. You release by merging it.

1. You merge a change with a note into `main`.
2. `rel ci` opens or updates the pull request from the branch `rel/release`. It contains the new versions and changelogs.
3. You merge that pull request.
4. `rel ci` builds, tags, and publishes.

## Set it up

1. Commit and push at least one [package](setup.md) to `main`.

2. Turn on the release pull request in `.rel/config.yml`:

	```yaml
	pr: pkg:git/github.com/t128n/rel@v0.1.0#recipes/github-pr.sh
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
	          git config --global url."https://x-access-token:$GH_TOKEN@github.com/t128n/rel".insteadOf "https://github.com/t128n/rel"
	        env:
	          GH_TOKEN: ${{ secrets.REL_DOWNLOAD_TOKEN }}
	      - run: rel ci
	        env:
	          GH_TOKEN: ${{ github.token }}
	```

5. Create a token that can read `t128n/rel`. Save it as the repository secret `REL_DOWNLOAD_TOKEN`. The default token can't read other private repositories, and `t128n/rel` is private. The `git config` line uses the same token to fetch the official recipes.

Add a step that installs whatever your build needs before `rel ci`. For the official `npm.sh` recipe, also sign in to npm in that job.

## Good to know

- To change the text of a release, edit the notes in `.rel/` on `main`. `rel` overwrites the `rel/release` branch each time.
- `fetch-depth: 0` gives `rel` the full history. Without it, the release notes don't [link to pull requests](reference.md#links).
- Pull requests that the default token opens don't start other workflows. If your release pull request needs checks, give `rel ci` a token from a GitHub App or a personal access token.
- On GitHub Enterprise Server, `gh` reads its token from `GH_ENTERPRISE_TOKEN` instead of `GH_TOKEN`. Use that name for the `rel ci` step.
- If a job fails, see [Fix a failed release](troubleshooting.md).

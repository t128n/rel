# rel

`rel` releases software from Git. You write a short note with each change. When you release, `rel` works out the next version from the notes, updates the changelog, builds, tags, and publishes. It works for one package or many in the same repository.

```console
$ rel add -f "Say hello"
noted a feature for hello in .rel/hello-say-hello.md

$ rel
hello  0.0.0 -> 0.1.0
  feature   Say hello

release with `rel release`
```

## Install

`rel` runs on Linux x86-64 with glibc 2.34 or later. It needs `git`. Publishing to GitHub also needs the [GitHub CLI](https://cli.github.com), signed in.

```sh
mkdir -p ~/.local/bin
gh release download --repo t128n/rel --pattern rel-linux-x86_64 --output ~/.local/bin/rel
chmod +x ~/.local/bin/rel
rel --version
```

If the shell can't find `rel`, add `~/.local/bin` to your `PATH`. On another platform, [build it from source](CONTRIBUTING.md).

## Release a change

Run these in a Git repository that has an `origin` remote:

```sh
rel add "Fix the login"
git commit -am "Fix the login"
git push
rel release --dry-run
rel release
```

The first `rel add` creates `.rel.yml`, the only file a package needs. `rel release` shows the plan and asks before it changes anything.

## Where to go next

1. [Make your first release](docs/getting-started.md) in a practice repository. Nothing leaves your machine.
2. [Set up your own project](docs/setup.md) with a build, artifacts, publishing, and several packages.
3. [Release from CI](docs/ci.md) by merging a pull request.

Look things up:

- [Commands and settings](docs/reference.md)
- [Write a recipe](docs/recipes.md) to publish somewhere `rel` doesn't know
- [Fix a failed release](docs/troubleshooting.md)
- [How a release works](docs/how-it-works.md)

To change `rel` itself, read [CONTRIBUTING.md](CONTRIBUTING.md).

## Limits

- `rel` doesn't support prerelease versions such as `1.0.0-beta.1`.
- Releasing a package doesn't release the packages that depend on it.
- `rel` doesn't update lockfiles.
- `rel` is tested on Linux only.

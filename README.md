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

Docs: [t128n.github.io/rel](https://t128n.github.io/rel/docs/)

## Install

`rel` runs on Linux, macOS with Apple silicon, and Windows. With [mise](https://mise.jdx.dev), the command is the same on all of them:

```sh
mise use -g github:t128n/rel
```

Or download it with the GitHub CLI. On macOS, replace `rel-linux-x86_64` with `rel-macos-arm64`:

```sh
mkdir -p ~/.local/bin
gh release download --repo t128n/rel --pattern rel-linux-x86_64 --output ~/.local/bin/rel
chmod +x ~/.local/bin/rel
```

[Install rel](https://t128n.github.io/rel/docs/install/) has the command for Windows and lists the requirements.

## Use it

- [Make your first release](https://t128n.github.io/rel/docs/getting-started/) in a practice repository
- [Set up your project](https://t128n.github.io/rel/docs/setup/)
- [Release from CI](https://t128n.github.io/rel/docs/ci/)
- [Commands and settings](https://t128n.github.io/rel/docs/reference/)

To change `rel` itself, read [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)

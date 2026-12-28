---
title: Install rel
description: Download rel for Linux or macOS.
---

`rel` runs on:

- Linux with glibc 2.34 or later, on x86-64 or, from version 0.3.0, ARM64
- macOS 15 or later with Apple silicon

It needs `git`. To publish to GitHub you also need the [GitHub CLI](https://cli.github.com), signed in.

## Download it

On Linux. For ARM64, replace `x86_64` with `arm64`:

```sh
mkdir -p ~/.local/bin
gh release download --repo t128n/rel --pattern rel-linux-x86_64 --output ~/.local/bin/rel
chmod +x ~/.local/bin/rel
rel --version
```

On macOS:

```sh
mkdir -p ~/.local/bin
gh release download --repo t128n/rel --pattern rel-macos-arm64 --output ~/.local/bin/rel
chmod +x ~/.local/bin/rel
rel --version
```

If the shell can't find `rel`, add `~/.local/bin` to your `PATH`.

## Update it

Run the same `gh release download` command with `--clobber`, then `chmod +x` again. The [changelog](https://github.com/t128n/rel/blob/main/CHANGELOG.md) says what changed.

## On another platform

There are no other builds. You can [build `rel` from source](https://github.com/t128n/rel/blob/main/CONTRIBUTING.md#build-and-test), but the automated tests run on Linux only.

Next, [make your first release](getting-started.md).

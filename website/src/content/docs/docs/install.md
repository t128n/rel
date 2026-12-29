---
title: Install rel
description: Download rel for Linux, macOS, or Windows.
---

`rel` runs on:

- Linux with glibc 2.34 or later, on x86-64 or, from version 0.3.0, ARM64
- macOS 15 or later with Apple silicon
- From version 0.3.0, Windows 10 or later on x86-64

It needs `git`. On Windows, that is [Git for Windows](https://gitforwindows.org), which also brings the `sh` that runs your build commands and recipes. To publish to GitHub you also need the [GitHub CLI](https://cli.github.com), signed in.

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

On Windows, in PowerShell:

```powershell
$bin = "$HOME\.local\bin"
New-Item -ItemType Directory -Force $bin | Out-Null
gh release download --repo t128n/rel --pattern rel-windows-x86_64.exe --output "$bin\rel.exe"
& "$bin\rel.exe" --version
```

Then add that folder to your `Path` and open a new terminal:

```powershell
[Environment]::SetEnvironmentVariable("Path", [Environment]::GetEnvironmentVariable("Path", "User") + ";$bin", "User")
```

## Update it

Run the same `gh release download` command with `--clobber`. On Linux and macOS, run `chmod +x` again too. The [changelog](https://github.com/t128n/rel/blob/main/CHANGELOG.md) says what changed.

## On another platform

There are no other builds. You can [build `rel` from source](https://github.com/t128n/rel/blob/main/CONTRIBUTING.md#build-and-test), but the automated tests run on Linux and Windows only.

Next, [make your first release](getting-started.md).

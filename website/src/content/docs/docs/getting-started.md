---
title: Make your first release
description: Release a small practice project with rel, without publishing anything.
---

You will release a small project called `hello` to a Git remote on your own machine. You need `git` and [`rel`](install.md).

## 1. Create the project

The bare repository `remote.git` stands in for GitHub.

```sh
mkdir rel-practice && cd rel-practice
git init --bare -b main remote.git
git init -b main hello && cd hello
git remote add origin ../remote.git
echo "hello" > app.txt
git add app.txt
git commit -m "Start"
git push -u origin main
```

## 2. Add a note

```console
$ rel add -f "Say hello"
made .rel.yml, starting from 0.0.0
noted a feature for hello in .rel/hello-say-hello.md
```

`-f` marks the change as a feature. `rel` created two files and staged both:

- `.rel.yml` holds the name and version of the package.
- `.rel/hello-say-hello.md` holds the note.

Commit them with your change:

```sh
git commit -m "Say hello"
git push
```

## 3. See what is pending

```console
$ rel
hello  0.0.0 -> 0.1.0
  feature   Say hello

release with `rel release`
```

A feature raises the minor version, so the next version is `0.1.0`.

## 4. Release

Answer `y` when `rel` asks:

```console
$ rel release
hello  0.0.0 -> 0.1.0  (tag hello@0.1.0)
  feature   Say hello
  no recipes, so this only makes the tag
release? [y/N] y
tagged hello@0.1.0
released hello@0.1.0
```

## 5. Look at the result

```console
$ git log --oneline --decorate -1
7458048 (HEAD -> main, tag: hello@0.1.0, origin/main) Release hello 0.1.0
```

Your commit hash will differ. The release commit updated `.rel.yml`, wrote `CHANGELOG.md`, and deleted the note. `rel` pushed the commit and the tag together.

Delete `rel-practice` when you are done. Next, [set up your own project](setup.md).

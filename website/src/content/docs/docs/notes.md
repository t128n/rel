---
title: Write notes
description: Describe a change so that rel can pick the version and write the changelog.
---

A note says what changed, in the words of someone who uses the package. `rel` works out the version from your notes and copies their text into the changelog.

Add a note with every change that users notice, and commit it with the change:

```sh
rel add "Fix the login"
```

This is a fix. Use `-f` for a feature and `-b` for a breaking change. The largest change among the pending notes [decides the next version](reference.md#version-changes).

## Say what users notice

Write for someone who uses the package and hasn't seen the code. Start with what they notice:

| Instead of | Write |
|---|---|
| Fix null check in session handler | Fix a crash when you sign in with an expired session |
| Refactor config loading | No note, because nobody notices |
| Rename `timeout` option | Rename the `timeout` option to `timeoutMs`. Update your config, because `timeout` is now ignored |

`rel add "TEXT"` is for one line. If a change needs more, such as steps to upgrade or an example, open the note and add paragraphs below the first one. You can also send the whole text to `rel add -`. If you run `rel add` without a text, it asks for one.

If fixes, features and breaking changes aren't enough, [add your own types](reference.md#types-of-changes).

## Edit a note

`rel add` writes notes for you. You can also edit them or write them by hand:

```markdown
---
api: fix
web: feature
---

Fix the login
```

Each line in the header names a package and `fix`, `feature`, or `breaking`. The text below the header goes into the changelog. It can be any Markdown.

To drop a note, delete its file.

## Links

Each entry in a changelog, a release, and the release pull request links to the pull request that added the note. If there was none, it links to the commit. `rel` finds the number in the subject of the commit on your branch, such as `Fix the login (#12)` or `Merge pull request #12 from ...`. Each release also links to a comparison with the last tag.

This works when `origin` is on `github.com` or `*.ghe.com`. For GitHub Enterprise Server, set the address in `.rel/config.yml`:

```yaml
repository: https://github.example.com/me/project
```

Links need the full Git history. In a shallow clone, `rel` leaves out the links to pull requests and says so.

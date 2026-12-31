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
| Refactor config loading | No note, or one of the type [`none`](#changes-that-nobody-notices), because nobody notices |
| Rename `timeout` option | Rename the `timeout` option to `timeoutMs`. `timeout` is now ignored |

`rel add "TEXT"` is for one line. If a change needs more, such as an example, open the note and add paragraphs below the first one. You can also send the whole text to `rel add -`. If you run `rel add` without a text, it asks for one.

If fixes, features and breaking changes aren't enough, [add your own types](reference.md#types-of-changes).

## Say how to upgrade

A breaking change needs a line that says what to do. Add it with `-u`:

```sh
rel add -b "Rename the \`timeout\` option to \`timeoutMs\`" -u "Rename it in your config. The value stays the same."
```

This adds a paragraph that starts with `Upgrade:`. `rel check` reports breaking notes without one.

## Changes that nobody notices

If you [require notes in pull requests](ci.md#require-notes), a change that nobody notices needs a note too. It has the type `none`:

```sh
rel add -t none "Rename a test"
```

It doesn't cause a release or appear in the changelog.

## Teach a coding agent

The skill [`rel-notes`](https://github.com/t128n/rel/blob/main/skills/rel-notes/SKILL.md) tells an agent when a change needs a note and how to write it. Copy its folder to where your agent looks for skills, such as `.claude/skills`.

## Edit a note

`rel add` writes notes for you. You can also edit them or write them by hand:

```markdown
---
api: fix
web: feature
---

Fix the login
```

Each line in the header names a package and `fix`, `feature`, `breaking`, or `none`. The text below the header goes into the changelog. It can be any Markdown.

To drop a note, delete its file.

## Links

Each entry in a changelog, a release, and the release pull request links to the pull request that added the note. If there was none, it links to the commit. `rel` finds the number in the subject of the commit on your branch, such as `Fix the login (#12)` or `Merge pull request #12 from ...`. Each release also links to a comparison with the last tag.

This works when `origin` is on `github.com` or `*.ghe.com`. For GitHub Enterprise Server, set the address in `.rel/config.yml`:

```yaml
repository: https://github.example.com/me/project
```

Links need the full Git history. In a shallow clone, `rel` leaves out the links to pull requests and says so.

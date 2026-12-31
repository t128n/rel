---
name: rel-notes
description: Write the release note for a change in a repository that uses rel (it has a .rel.yml file). Use before committing a change to a package, when later commits change what it does, and when `rel check` fails.
---

# Release notes with rel

Every change to a package needs a note in `.rel/`, committed with the change. The note goes into the changelog word for word and decides the next version.

## Add a note

```sh
rel add -p api "Fix the login for passwords that contain a space"
```

`rel add` writes the file and stages it. Repeat `-p` if the change affects several packages.

| Option | For | Version |
|---|---|---|
| none of these | Something works as it was meant to | patch |
| `-f` | Users can do something new | minor |
| `-b` | A normal setup stops working until the user acts. Needs `-u` | major, or minor before 1.0 |
| `-t none` | Users won't notice, such as a refactoring or a new test. Say what changed | no release |

A repository can have more types, under `types` in `.rel/config.yml`. Use one with `-t` if it fits better.

If you aren't sure whether a change breaks something for users, ask. Don't guess.

## Say how to upgrade

`-u` adds the steps. A breaking change needs them.

```sh
rel add -p api -b "Remove \`api run --all\`" -u "Use \`api run --every\`. It takes the same values."
```

## Write for users

- Start with a verb, such as Add, Fix or Remove. Say what is different for the user, in one to three sentences.
- Name the command, setting or file.
- For a fix, name the problem that users saw.
- Leave out how the code does it, file names in the source, and the history of the work.
- Write one note for each change that users notice.

If a pending note already covers the feature you are changing, edit that file in `.rel/`. For a fix to something that was never released, use `-t none` if the pending note is still right.

## Check it

Commit first, then compare with the branch you will merge into:

```sh
rel check origin/main
```

If it says that a package has no new note, add the missing note and commit it. Use `-t none` only when users won't notice the change, never to silence the check.

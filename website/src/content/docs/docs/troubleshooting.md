---
title: Fix a failed release
description: Find out whether the tag exists, then fix the problem and finish the release.
---

Read the last line that `rel` printed. It tells you whether the tag exists.

## The release stopped before the tag

The message says that nothing was tagged, or names a problem without saying that a tag exists. Nothing was pushed or published.

1. Fix the problem, then commit and push the fix.
2. Run `rel release` again. In CI, the push starts the next attempt.

## A recipe failed after the tag

The message says "tagged but not fully published".

1. Fix the problem, such as an expired token.
2. Run the command from the message, for example `rel release api@1.3.0`. In CI, re-run the failed job.

`rel` builds the tagged commit again and runs all its recipes. The official recipes skip what is already published. `rel` uses the `publish` setting and the recipes in your working folder. You can therefore fix a broken recipe, or change its version, without a new release.

## Messages

| Message | What to do |
|---|---|
| `commit and push your changes to .rel/ and .rel.yml first` | Commit and push the notes and settings |
| `main and origin/main differ; push or pull first` | Push or pull until both are on the same commit |
| `... would be older than ...` | Pick a prerelease name that sorts later, such as `rc` after `beta`, or run `rel pre exit` |
| `nothing to release; add a note with rel add` | Add a note, then commit and push it |
| `... changed, but has no new note ...` | Add a note as the message says, and commit it |
| `... is breaking, but doesn't say how to upgrade ...` | Add an [`Upgrade:` line](notes.md#say-how-to-upgrade) to the note |
| `this clone has no common commit with ...` | Set `fetch-depth: 0` in the checkout step, or run `git fetch --unshallow` |
| `this folder isn't in a package; name one with -p` | Change to a package folder, or add `-p PACKAGE` |
| `add --yes to release without a prompt` | Add `--yes`. There is no terminal to ask on |
| `... has no version 1.2.0 to update` | Make the file match `version` in `.rel.yml`, mark the line with `rel-version`, or [name the key](setup.md#keep-other-files-on-the-same-version) |
| `tag ... already exists; to continue after it, set ...` | Set `version` in `.rel.yml` as the message says. `rel` then releases the version after it |
| `git doesn't allow a tag called ...` | Set `tag` in `.rel.yml` to a prefix without spaces, such as `my-app@` |
| `couldn't fetch the recipe ...` | Check that the tag or commit exists. For a private repository, check that `git fetch` works with its `https://` address |
| `preparing ... failed at ...` | Fix the `prepare` command, then release again. Nothing was tagged |
| `there's no type of change called ...` | Use one of the listed types, or [add your own](reference.md#types-of-changes) |
| `there's no recipe called ...` | Add the file to `.rel/recipes`, or use a [package URL](recipes.md) |
| `releases are pending; set pr ...` | [Turn on the release pull request](ci.md#set-it-up) |

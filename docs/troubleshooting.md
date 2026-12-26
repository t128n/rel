# Fix a failed release

Read the last line that `rel` printed. It tells you whether the tag exists.

## The release stopped before the tag

The message says that nothing was tagged, or names a problem with the build or a file. Nothing was pushed or published.

1. Fix the problem, then commit and push the fix.
2. Run `rel release` again. In CI, the push starts the next attempt.

## A recipe failed after the tag

The message says "It's tagged but not fully published".

1. Fix the problem, such as an expired token.
2. Run the command from the message, for example `rel release api@1.3.0`. In CI, re-run the failed job.

`rel` builds the tagged commit again and runs all its recipes. The included recipes skip what is already published. `rel` uses the recipes in your working folder, so you can fix a broken recipe without a new version.

## Messages

| Message | What to do |
|---|---|
| `commit and push your changes to .rel/ and .rel.yml first` | Commit and push the notes and settings |
| `main and origin/main differ; push or pull first` | Push or pull until both are on the same commit |
| `nothing to release; add a note with rel add` | Add a note, then commit and push it |
| `this folder isn't in a package; name one with -p` | Change to a package folder, or add `-p PACKAGE` |
| `add --yes to release without a prompt` | Add `--yes`. There is no terminal to ask on |
| `... has no version 1.2.0 to update` | Make the file match `version` in `.rel.yml`, or mark the line with `rel-version` |
| `notes are pending; set pr: github-pr ...` | [Turn on the release pull request](ci.md#set-it-up) |

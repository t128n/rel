---
title: How a release works
description: What rel does during a release, in which order, and why.
---

`rel` fetches the recipes and builds first, and pushes second. A missing recipe or a broken build therefore never leaves a tag behind.

## The steps

1. Check out the commit into a temporary folder and fetch the recipes.
2. Update the versions and changelogs, delete the released notes, and run the `prepare` commands.
3. Run the build and collect the artifacts.
4. Push the commit and the tags.
5. Run the recipes.

Where `rel` starts depends on what you release:

| You release | `rel` starts with | Steps it skips |
|---|---|---|
| Pending notes, with `rel release` | Notes | None |
| A merged release pull request | A commit that already has the new versions | Step 2. In step 4 it pushes only the tags |
| A tag again, such as `rel release api@1.3.0` | The tagged commit | Steps 2 and 4 |

## Why your working folder doesn't matter

`rel` checks out the commit into a temporary folder and works there. Your unfinished changes are never part of a release. The build also has to work from a clean checkout, so files that Git ignores aren't there.

## Why the push is the turning point

`rel` pushes the commit and all tags in one step. Git accepts all of them or none. The commit holds only the versions, changelogs, and notes that `rel` changed, not files that the build changed. If someone else pushed to the branch during the build, Git refuses the push and nothing is released.

After you merge a release pull request, the commit is already on the branch, so `rel` pushes only the tags. A newer push to the branch doesn't stop that.

Publishing can't be undone in the same way. If a recipe fails, the tag stays, and you [finish the release](troubleshooting.md#a-recipe-failed-after-the-tag) by naming it.

## How CI knows what to release

`rel` marks the newest changelog entry with a comment such as `<!-- rel 1.3.0 -->`. `rel ci` releases a package when that mark matches `version` in `.rel.yml` and the tag doesn't exist yet. A version that you typed by hand has no mark, so CI never publishes it.

If you released pending notes with `rel release` on your own machine, CI leaves that release alone, even when a recipe failed. CI does finish a merged release pull request, whoever started the release.

# How a release works

`rel` fetches the recipes and builds first, and pushes second. A missing recipe or a broken build therefore never leaves a tag behind.

```mermaid
stateDiagram-v2
    [*] --> Pending: rel release
    [*] --> Prepared: release PR merged
    [*] --> Tagged: rel release api@1.3.0
    Pending --> Building: update version and changelog
    Prepared --> Building
    Tagged --> Building
    Building --> Built: run build, collect artifacts
    Built --> Publishing: push commit and tags
    Publishing --> Released: run recipes
```

## Why your working folder doesn't matter

`rel` checks out the commit into a temporary folder and works there. Your unfinished changes are never part of a release. The build also has to work from a clean checkout, so files that Git ignores aren't there.

## Why the push is the turning point

`rel` pushes the commit and all tags in one step. Git accepts all of them or none. If someone else pushed to the branch during the build, Git refuses the push and nothing is released.

Publishing can't be undone in the same way. If a recipe fails, the tag stays, and you [finish the release](troubleshooting.md#a-recipe-failed-after-the-tag) by naming it.

## How CI knows what to release

`rel` marks the newest changelog entry with a comment such as `<!-- rel 1.3.0 -->`. `rel ci` releases a package when that mark matches `version` in `.rel.yml` and the tag doesn't exist yet. A version that you typed by hand has no mark, so CI never publishes it.

If you ran `rel release` on your own machine, CI leaves that release alone, even when a recipe failed.

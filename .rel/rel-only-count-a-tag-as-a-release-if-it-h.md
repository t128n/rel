---
rel: breaking
---

Only count a tag as a release if it has the form that `tag` names. A package at the top of the repository no longer treats tags like `v1.2.0` as its own. If the newest release of such a package has a `v` tag, set `tag: v` in its `.rel.yml` before you upgrade. `rel add` now sets it when it makes the first `.rel.yml` from `v` tags.

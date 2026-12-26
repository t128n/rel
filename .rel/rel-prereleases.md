---
rel: feature
---

Make prereleases of a single package. `rel pre beta -p api` starts versions like `api@0.0.4-beta.0`, and `rel pre exit -p api` goes back to stable. The stable release lists everything that changed since the last one.

Use the official recipes from `0.2.0`. They mark the GitHub release as a prerelease and publish to an npm tag like `beta`.

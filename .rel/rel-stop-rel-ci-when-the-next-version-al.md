---
rel: fix
---

Stop `rel ci` when the next version already has a tag, or when Git doesn't allow the tag. `rel` used to open a pull request for it, and then never released it.

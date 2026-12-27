---
rel: fix
---

Stop when a setting has a shape that `rel` can't use. A build step such as `- echo "Check: tests"` was left out without a message, and the release was tagged without it. Put quotes around the whole step.

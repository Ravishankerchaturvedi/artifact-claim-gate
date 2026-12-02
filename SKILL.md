---
name: artifact-claim-gate
description: Check text artifacts for names that must not appear in public output. Use before publishing generated documents, reports, or repository artifacts when a project supplies a configurable denylist.
---

# artifact-claim-gate

Run `artifact-claim-gate --config config.json artifact.md` before an artifact leaves a private workflow. Exit 0 means no configured name matched, 1 means a match was found, and 2 means the config or artifact could not be read.

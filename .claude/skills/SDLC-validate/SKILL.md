---
name: SDLC-validate
description: Read-only consistency validation across all SDLC artifacts. Verifies the structural invariants the skills maintain — index/file synchronization, link resolution, status legality and coherence, ID uniqueness, traceability orphans, requirement↔test verification, and Current State accuracy including git-verified assessment freshness. Reports findings with suggested corrections; changes nothing. Use before phase gates, after manual edits, or periodically.
---

From the repository root, read [`SDLC.md`](../../../SDLC.md) and [`PROJECT.md`](../../../PROJECT.md). Then read and follow [`.sdlc/workflows/validate.md`](../../../.sdlc/workflows/validate.md).

Use the complete user request, including any supplied arguments, task IDs, and constraints, as the input to the workflow. Resolve repository paths from the root and load the relevant phase files and affected component documents as directed by the workflow.

Command arguments follow when supplied.

$ARGUMENTS

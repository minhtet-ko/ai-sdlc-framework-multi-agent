---
name: SDLC-execute-task
description: Execute a development task from the implementation plan. Selects the next pending task when invoked bare, or uses user-provided context to identify the task otherwise. Derives actual scope from specification/design/decisions, implements with tests, handles design gaps, and updates task status. Use during the Code phase.
---

From the repository root, read [`SDLC.md`](../../../SDLC.md) and [`PROJECT.md`](../../../PROJECT.md). Then read and follow [`.sdlc/workflows/execute-task.md`](../../../.sdlc/workflows/execute-task.md).

Use the complete user request, including any supplied arguments, task IDs, and constraints, as the input to the workflow. Resolve repository paths from the root and load the relevant phase files and affected component documents as directed by the workflow.

Command arguments follow when supplied.

$ARGUMENTS

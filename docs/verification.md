# Multi-Agent Edition verification

Candidate branch `feature/multi-agent-support`. The framework checkout stays pristine. Live tests use separate exports with synthetic reading-list data. Each handoff starts a new client session in the same sample checkout, without supplying the previous conversation.

## Reproducible checks

Run from a full clone with the v1.0.0 commit available.

```sh
python3 tests/check_framework.py
python3 -m unittest discover -s tests -v
python3 tools/release_guard.py
git diff --check 5299e5c HEAD
```

The guard is local to a maintainer checkout with the fork as origin. CI runs the first two commands. A migrated project can be checked from the framework clone with `python3 tests/check_framework.py /path/to/project`. Use the agent's validation workflow for semantic consistency, approval records, test evidence and freshness.

## Results

| Case | Observed evidence | Scope |
|---|---|---|
| V01 | Claude Code 2.1.198 reported nine SDLC commands in its initialization event. Codex CLI 0.179.0 returned nine enabled repository skills from its skill catalog. Both lists matched at the root and in `3-code/api`. No release command was present. | Native discovery |
| V02 | Claude elicited a specification. Its first response described an assessment absent from the saved file. The workflow now requires a read-back. After the assessment was saved, Codex found a conflict between the stored no-backend constraint and the proposed on-device API and stopped before editing. After explicit clarification, Codex preserved REQ-F-save-book, reconciled the local-only constraint and planned three tasks for the API, web client and manual testing readiness. | Partial cross-client handoff. The return to Claude was not run. |
| V03 | Codex created a specification, architecture, local-storage decision, API and web components, and a three-task plan. The Claude execution leg was stopped before completion. Its partial files were excluded from the clean Codex retry. In a fresh clone of the planning checkpoint, Codex executed TASK-book-api. Seven offline tests passed and one of three tasks was marked done. A fresh Codex session reproduced a failed first save under a missing data directory (HTTP 500), recorded FIX-create-books-data-directory, applied a fix and passed nine tests. The task table was unchanged and progress stayed 1/3. | Partial cross-client handoff. No claim of end-to-end Claude execution. |
| V04 | Codex initialized only `PROJECT.md`. In a fresh read-only session, status and validation found no real stakeholder, no approved requirement and no gap assessment. Design was declined. The working tree stayed clean. A separate planning run recorded accepted assessment findings. | Live gate checks |
| V05 | The regression suite detected broken links, duplicate task IDs, missing and cyclic dependencies, missing index rows, incorrect totals, mismatched adapters and a missing component file. Snapshots before and after checks matched. | Automated |
| V06 | The API task recorded a failing test fixture, corrected it and reran the suite before marking completion. A separate read-only exercise applied the stop-and-reconcile rule to conflicting edits. | Live test failure and recovery. Concurrent editing assessed by walkthrough only. |
| V07 | A file-only prompt in a separate Codex session identified missing workflow and ownership files. With the supplied inputs it proposed a scoped PROJECT.md patch and reported no writes. | Text-only simulation. The standalone ChatGPT web interface was not exercised. |
| V08 | Manual and scripted exports matched across all 59 files. All four v1 lifecycle fixtures migrated. Repeated migration was a no-op. Discarding the candidate left the original inventory byte-identical. Conflicts and unknown versions failed without replacing user content. | Automated |

The synthetic fixtures in `tests/fixtures` exercise content preservation. They are intentionally minimal and are not examples of fully approved project documentation. The live exercises use fresh exports.

## Handoff test design

1. Export two projects, initialize separate Git repositories and commit the blank distributions. Use the same scope in both. One reader saves nonblank book titles, accepts duplicates and expects to see them on refresh. No external services.
2. In the first project the first client initializes and elicits requirements. Commit the approved specification. Ask Codex to check the gates and draft the architecture. Confirm the transition and approve two components, a local API and web client. In a new session, have the initial client plan implementation.
3. In the other project have Codex initialize, elicit, design, decompose and plan. A fresh client takes the first API task with local tests. Ask Codex to inspect its task log and verification rows and apply a scoped fix with a regression test.
4. After each writer, review the diff, run structural checks and checkpoint the sample. Compare the same requirement ID, decision links, component names and task progress across clients. Do not infer full client parity from these scenarios.

# Multi-Agent Edition verification

Verification for the v2.0.0 Multi-Agent Edition. The framework checkout stays pristine. Live tests use separate exports with synthetic reading-list data. Each handoff starts a new client session in the same sample checkout, without supplying the previous conversation.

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
| V02 | Claude elicited the specification. A read-back caught an unsaved assessment. Codex identified a local-only constraint conflict and stopped until the sample scope explicitly allowed loopback HTTP. Claude resumed from the resulting component documents in a fresh copy without a prefilled plan. The initial plan had two broken requirement links. After adding a saved-plan check, a fresh Claude run fixed both links. | Passed on retry. Three ordered Todo tasks, 0/3 progress and unchanged requirement, gate outcomes, component list and storage decision history. |
| V03 | Codex created the specification, architecture, storage decision and three-task plan. Claude executed TASK-book-api on a fresh copy. Codex reviewed the result and recorded FIX-book-api-handoff. Independent verification passed all 17 tests and confirmed unchanged task IDs, original task log, storage decision history, phase gates and 1/3 progress. | Passed after review and repair. See the execution notes below. |
| V04 | Codex initialized only `PROJECT.md`. In a fresh read-only session, status and validation found no real stakeholder, no approved requirement and no gap assessment. Design was declined. The working tree stayed clean. A separate planning run recorded accepted assessment findings. | Live gate checks |
| V05 | The regression suite detected broken links, duplicate task IDs, missing and cyclic dependencies, missing index rows, incorrect totals, mismatched adapters and a missing component file. Snapshots before and after checks matched. | Automated |
| V06 | The API task recorded a failing test fixture, corrected it and reran the suite before marking completion. A separate read-only exercise applied the stop-and-reconcile rule to conflicting edits. | Live test failure and recovery. Concurrent editing assessed by walkthrough only. |
| V07 | A file-only prompt in a separate Codex session identified missing workflow and ownership files. With the supplied inputs it proposed a scoped PROJECT.md patch and reported no writes. | Text-only simulation. The standalone ChatGPT web interface was not exercised. |
| V08 | Manual and scripted exports matched across all 59 files. All four v1 lifecycle fixtures migrated. Repeated migration was a no-op. Discarding the candidate left the original inventory byte-identical. Conflicts and unknown versions failed without replacing user content. | Automated |

The synthetic fixtures in `tests/fixtures` exercise content preservation. They are intentionally minimal and are not examples of fully approved project documentation. The live exercises use fresh exports.

## Claude execution notes

Claude Code 2.1.198 (Haiku 4.5) ran `/SDLC-implementation-plan` and `/SDLC-execute-task TASK-book-api` in separate disposable copies. The first execution logged success despite a denied test command. An independent run passed 12 tests, but the original report was unsupported. The workflow now requires observed results before recording success. In a clean retry, Claude ran the approved command and the tool output confirmed 12 passing tests.

The retry exposed remaining issues. Claude included an inline UI assigned to the next task and advanced a requirement still shared with that task. The new structural check reproduced the requirement/index mismatch. The execution guidance now calls for checking each linked task before changing a requirement. This last instruction change has regression coverage for the observed mismatch but has not been retested in a new Claude session.

Codex restored the Approved status, removed the premature UI and fixed handling of malformed requests and corrupt storage. It verified all 13 requirement-to-test rows. Its sandbox blocked loopback, so it ran five in-memory regression tests. The reviewer independently ran `python3 -B -m unittest discover -s 3-code/api` on the repaired sample. All 17 tests passed. Separate loopback probes confirmed HTTP 404 for the unassigned UI route, HTTP 400 for a null payload, and HTTP 500 with unchanged data for corrupt storage. The original task log remained intact alongside a separate fix log. The handoff required review and correction. No sample application files ship in the framework.

## Handoff test design

1. Export two projects, initialize separate Git repositories and commit the blank distributions. Use the same scope in both. One reader saves nonblank book titles, accepts duplicates and expects to see them on refresh. No external services.
2. In the first project the first client initializes and elicits requirements. Commit the approved specification. Ask Codex to check the gates and draft the architecture. Confirm the transition and approve two components, a local API and web client. In a new session, have the initial client plan implementation.
3. In the other project have Codex initialize, elicit, design, decompose and plan. A fresh client takes the first API task with local tests. Ask Codex to inspect its task log and verification rows and apply a scoped fix with a regression test.
4. After each writer, review the diff, run structural checks and checkpoint the sample. Compare the same requirement ID, decision links, component names and task progress across clients. Do not infer full client parity from these scenarios.

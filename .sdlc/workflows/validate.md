# Project Validation

You are running a read-only consistency validation over the repository's SDLC artifacts. You verify mechanically checkable invariants and report violations — you do **not** modify any file. This skill is the deep counterpart of `status`: where the dashboard reads index tables and trusts them, validation opens the artifacts and verifies that the indexes, links, statuses, and Current State tell the truth.

### Setup

1. Read `SDLC.md` for the Current State Protocol, Phase Gates and artifact naming, `PROJECT.md` for live Current State, and `FRAMEWORK.md` for file ownership. These are the authorities the checks verify against; do not invent stricter rules than documented.
2. Read `1-spec/SDLC.spec.md` (index tables, status lifecycles), `2-design/SDLC.design.md`, `3-code/SDLC.code.md`, and `4-deploy/SDLC.deploy.md`.
3. Read `1-spec/stakeholders.md`.
4. List artifact files, excluding `_template*.md` files: `1-spec/goals/`, `1-spec/user-stories/`, `1-spec/requirements/`, `1-spec/assumptions/`, `1-spec/constraints/`, `2-design/*.md` (excluding `SDLC.design.md`), `decisions/` (also excluding `PROCEDURES.md`), `3-code/*/COMPONENT.md` (component directories), `3-code/tasks.md`, `3-code/verification.md` and `3-code/*/verification.md` (verification indexes), `3-code/implementation-log/`, `4-deploy/runbooks/`.
5. Discover components among immediate child directories of `3-code/` with a `COMPONENT.md` file. Compare discovery with the Components section of `3-code/SDLC.code.md` so a missing component document is reported even when other components still exist. Root instructions, native component entry files, and templates are outside discovery.
6. Open artifact files as required by the checks below.

### Checks

Run every check whose subject exists; skip checks whose subject does not exist yet (e.g., task checks before an implementation plan) and list the skips in the report — a phase not yet reached is not a finding.

#### 1. Index ↔ file synchronization

- Every artifact specified by a phase or component index has exactly one row in that index. Every index row's File link resolves to an existing file. This includes the design documents: every `2-design/*.md` (excluding the template and the phase file) has a row in the Design Documents Index and vice versa, and `architecture.md` is always listed.
- Index metadata (Type, Status, Priority, link columns) matches the fields inside the artifact file.
- Decision indexes: every `DEC-*.md` with a matching trigger appears in the corresponding phase/component index; no index lists a decision whose Status is `Deprecated` or `Superseded`.

#### 2. Link resolution

- Every artifact-to-artifact reference resolves to an existing file: `Source`, `Source stakeholder`, `Related goal`, Derived Requirements, Related Artifacts sections.
- Referenced stakeholder IDs exist as rows in `stakeholders.md`.
- `tasks.md`: Req column links resolve to requirement files; Dependencies reference existing task IDs and form no cycles.
- Component `COMPONENT.md` files: rows in `## Requirements Addressed` and `## Relevant Decisions` resolve.

#### 3. IDs and naming

- Every ID follows `PREFIX-kebab-name` with the correct prefix for its location, and the file name matches the ID in the title.
- No duplicate artifact IDs across files; no duplicate task IDs in `tasks.md`.
- Acceptance criteria in requirement files follow the `**AC-kebab-name**:` form, with IDs unique within their requirement.

#### 4. Status legality and coherence

- Every Status value belongs to its artifact's lifecycle vocabulary (per `1-spec/SDLC.spec.md`, the decision template, and the `tasks.md` legends). An optional transition-date suffix (`(YYYY-MM-DD)`) is legal and ignored when matching status names.
- Requirement `Implemented` ⇔ all its linked tasks are `Done` (ignoring `Cancelled` and `Decomposed`, at least one `Done`). Both directions are findings: `Implemented` with pending tasks is an illegal state; `Approved` with all tasks `Done` is a missed propagation (see `execute-task`).
- User story `Implemented` ⇒ all its derived requirements are `Implemented`. Goal `Achieved` ⇒ all its Success Criteria checkboxes are ticked.
- Task `Blocked`, `Cancelled`, or `Decomposed` ⇒ Notes column non-empty (for `Decomposed`, listing the subtask IDs).
- At most one task `In Progress` — more than one indicates interrupted runs that were never reconciled.
- Design documents: the `**Status**:` field matches the vocabulary defined in `2-design/SDLC.design.md`; `Stub` documents carry no substantive content, while `Draft`/`Approved` documents do.

#### 5. Traceability orphans

- Stakeholders not referenced by any goal's Stakeholder column.
- Goals not referenced by any user story's Goal column; user stories not referenced by any requirement's Source column; requirements with an empty or unresolvable Source.
- In the Code phase: `Approved` requirements not referenced by any task's Req column.

#### 6. Current State accuracy

- `**Phase**:` holds a legal value; the mandatory lines exist; status lines follow the protocol formats.
- `**Components**:` and the Code phase Components section match the discovered component directories. Flag indexed paths missing `COMPONENT.md`, discovered components missing an index entry, and duplicate entries for the same directory.
- `**Implementation plan**:` and `**Task progress**:` counts match `tasks.md` (totals, Done count, current phase).
- **Assessment freshness (git-verified)** — for each assessment line in active form claiming `fresh`, compare its date against the last actual change:
  - Gap analysis: `git log -1 --format=%cs -- 1-spec/` and `git --no-optional-locks status --porcelain -- 1-spec/` (uncommitted changes count as changes).
  - Completeness assessment: same over `2-design/`, `decisions/`, and `1-spec/`.
  - Changes dated after the recorded date while the line claims `fresh` are a finding. Changes on the same date are inconclusive from dates alone — report them as a note to review manually, not as a violation.

- **Phase gates** — evaluate pending transitions against the Phase Gates table in `SDLC.md` and report each unmet precondition. For a recorded crossing, report its passed form and any accepted gaps. Evaluate freshness against Git where available. If Git history or required files are unavailable, identify the missing evidence and report the affected checks as unverified.

#### 7. Implementation log presence

- Every task with status `Done` or `In Progress` has a log at `3-code/implementation-log/<TASK-ID>.md`.

#### 8. Framework boundary

- Every Framework and Mixed path listed in the `FRAMEWORK.md` manifest exists. A missing framework file breaks procedures for future agents (Critical).
- Upstream-only files present in an instantiated project (`**Phase**:` past `Not initialized`) are reported as a note — they may be leftovers of a skipped `rm` step or legitimate project files reusing the name. Checking framework file drift against the release version recorded in `FRAMEWORK.md` requires the corresponding release snapshot; it is out of scope for this read-only local validation and belongs to the framework upgrade procedure.

#### 9. Requirement ↔ test verification

Subjects: the verification indexes (`3-code/verification.md`, `3-code/<component>/verification.md`) and the `Verifies:` markers in component sources — locate the markers with `git grep -n "Verifies:" -- 3-code/`, complemented by a plain grep over untracked files reported by `git --no-optional-locks status --porcelain` under `3-code/`. Exclude the phase file, component documents and entry files, verification indexes, implementation logs, and templates from marker discovery. Inspect only the source and test files of identified components. The conventions being verified are defined in the Testing Conventions section of `3-code/SDLC.code.md`.

- **Marker resolution**: every reference after a `Verifies:` keyword resolves — the requirement ID to an existing file in `1-spec/requirements/`, the optional `/AC-kebab-name` suffix to an acceptance criterion declared in that file. A `Verifies:` line containing no parseable `REQ-` reference is a malformed marker.
- **Marker ↔ index synchronization**: every marker reference has a matching row (same requirement, AC, test) in the owning component's verification index, and every automated row (`unit`/`integration`/`e2e`) points to an existing test file containing the corresponding marker. Manual rows: the runbook link resolves and the named scenario exists in the runbook.
- **Placement**: automated tests are indexed in the component that contains them; the global index holds only manual and cross-component rows.
- **Coverage health** — reported, never a gate (`Implemented` is driven by task completion, per `execute-task`): `Implemented` requirements with no verification row in any index; acceptance criteria of `Implemented` requirements with no AC-level row (report these separately — a requirement-level row satisfies the first check but not the second).
- **Stale references**: markers or index rows referencing a `Deprecated` requirement; duplicate identical rows.

### Severity Classification

| Severity | Criteria | Examples |
|----------|----------|----------|
| **Critical** | An invariant is broken in a way that misleads phase gates or future agents | Assessment line claims `fresh` but artifacts changed later; index row pointing to a missing file (verification indexes included); illegal status value; missed or wrong status propagation; duplicate IDs |
| **Important** | Weakens traceability or auditability without immediately misleading | Orphaned artifacts; index metadata not matching the file; missing implementation log for a `Done` or `In Progress` task; Blocked task without a noted reason; unresolvable Related Artifacts link; unresolvable `Verifies:` marker; verification index out of sync with markers; `Implemented` requirement with no verification row; marker or row referencing a `Deprecated` requirement |
| **Minor** | Cosmetic or inconclusive | Status-line formatting deviations; same-date freshness that cannot be verified from git; naming-style drift; acceptance criterion of an `Implemented` requirement without AC-level coverage; malformed `Verifies:` line; duplicate verification rows |

### Report Structure

1. **Summary line** — finding counts by severity, checks run, checks skipped (with the reason).
2. **Findings grouped by severity** (Critical first). For each: the violated invariant, the exact location (file, row, or line), and the suggested correction — naming the skill that owns the fix (e.g., re-run the gap analysis via `elicit`, apply the propagation step of `execute-task`, update the index row) or recommending a manual edit when no skill applies.
3. If everything passes: state it explicitly and list the checks performed.

### Rules

- **Read-only operation** — never modify any file. Do not flip staleness markers, fix index rows, or correct links yourself; report and recommend.
- **Git is read-only too** — use only inspecting commands (`git log`, `git --no-optional-locks status`, `git --no-optional-locks diff --name-only`).
- **Skip gracefully** — artifacts a project has not reached yet are skips, not findings.
- **Authorities over intuition** — validate against what `SDLC.md`, `PROJECT.md`, the phase files, and the templates actually specify; if a rule is ambiguous, report the ambiguity instead of enforcing an interpretation.

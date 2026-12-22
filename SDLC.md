## Language Policy

**All AI outputs must be in English**, regardless of the language used in user prompts. This applies to code, comments, documentation, configuration files, commit messages, and response text.

## Memory Policy

**Do not use private agent memory, chat history or user-level settings to store project information**. All project knowledge — domain context, team structure, constraints, decisions, and any other relevant information — must be captured exclusively through the SDLC artifact system (stakeholders, constraints, assumptions, goals, requirements, decisions, etc.). This ensures all knowledge is structured, traceable, and available to every team member working on the project.

---

## Current State Protocol

The `### Current State` subsection in [`PROJECT.md`](PROJECT.md) is the machine-readable project status shared by all skills. Its structure:

- **`**Phase**:`** — mandatory first line. One of: `Not initialized`, `Specification`, `Design`, `Code`. Every skill validates its applicability against this field before acting.
- **`**Summary**:`** — mandatory. One or two sentences of free text describing where the project stands.
- **Standardized status lines** — each optional, appearing at most once, added when its activity first occurs, then updated in place; never removed:

| Line | Format | Primary maintainer |
|------|--------|--------------------|
| `**Spec artifacts**:` | artifact types worked on so far | elicit |
| `**Gap analysis**:` | active or passed form — see Assessment lines below | elicit |
| `**Design documents**:` | drafting status per document | design |
| `**Completeness assessment**:` | active or passed form — see Assessment lines below | design |
| `**Components**:` | comma-separated component names | decompose |
| `**Implementation plan**:` | `created YYYY-MM-DD — N phases, M tasks` | implementation-plan |
| `**Task progress**:` | `D/M tasks done — currently in Phase N (name)` | execute-task |

**Assessment lines** — `**Gap analysis**:` and `**Completeness assessment**:` record the run date, a `fresh`/`stale (reason)` marker, and the compact list of open issues: `YYYY-MM-DD — fresh — open: <Severity>: <short summary>; …` (or `— no issues` when the run found none). An issue is removed from the list when a change corrects it; when the last one goes, the tail becomes `all issues resolved`. A new run overwrites the whole line. When the corresponding phase gate is passed, the issue list is removed, keeping the date and how the gate was passed: `passed: no issues`, `passed: all issues resolved`, or `passed: user accepted remaining issues (<counts by severity>)` — `not performed — passed: user accepted to proceed` if no run was recorded. A line with a `fresh`/`stale` marker is in **active form**; after the gate it is in **passed form**.

Maintenance rules — they apply to **every** artifact change, whether performed inside a skill or not:

1. **Same-operation update**: update the affected lines in the same operation as the artifact change they reflect.
2. **Staleness** (active-form assessment lines only): changes to Specification artifacts flip `**Gap analysis**:` to `stale (artifacts changed since)`; changes to design documents or decisions flip `**Completeness assessment**:` to `stale (design changed since)`, and Specification changes flip it too (`stale (spec changed since)`). Exception: a change that only corrects listed open issues updates the list instead, and status-only lifecycle advancements (e.g., `Approved → Implemented`) do not flip the marker.
3. **Phase transitions**: `**Phase**:` is first set to `Specification` by `init`. After initialization it changes only when a phase gate is crossed (see Phase Gates); the crossed gate's assessment line switches to its passed form.

---

## Working Agreement

All changes to this repository are made by AI agents following these instructions — ideally through the skills, which encode the full procedures.

- **Framework vs. project content**: [`FRAMEWORK.md`](FRAMEWORK.md) declares which files belong to the framework and which to the project, with modification and upgrade rules per category — consult it before modifying anything beyond project content.
- **Free-prompting** (agent work outside a skill) carries risk: an agent acting in a context a skill covers, without following that skill's procedures (see Cross-Skill Artifact Procedures below), can introduce inconsistencies. Prefer invoking the skill; otherwise follow its procedures.
- **AI tools unaware of these instructions** (e.g., a dependency-update bot) can introduce inconsistencies, even severe ones — one non-exhaustive example: violating a recorded constraint about the very dependency versions to use. Avoid them, or route their output through an agent that checks it against constraints and decisions before it lands.
- **Recurring procedures deserve skills**: when the project's development calls for a procedure that will be repeated and is not covered by the existing skills, codify it as a new dedicated skill that integrates organically with the existing ones — considering the existing rules and indications (the Current State Protocol, the phase gates, the cross-skill procedures, the shared procedures in `.sdlc/shared/`). Name project-created skills **without** the `SDLC-` or `sdlc-` prefix — both are reserved for framework skills (see `FRAMEWORK.md`).
- **Manual editing must never happen**: direct edits that bypass these instructions (e.g., a human editing files by hand) too easily introduce inconsistencies or break the rules, and they defeat the tracking system (decision histories, implementation logs, Current State). If a manual edit happens anyway, run `validate`: it helps by detecting many structural inconsistencies and suggesting where corrections belong, but it cannot catch every possible kind of damage — review the edit's effects yourself.

---

### Session and handoff

Resolve repository paths from the root and Markdown links from their containing files. Read the native entry point when available, this file and `PROJECT.md` before acting. Workflow names refer to the corresponding files in [`.sdlc/workflows/`](.sdlc/workflows/). Read only the applicable workflows and their referenced procedures. Load the relevant phase files and decision indexes, then read matching active records before working.

Use one writer at a time. Recheck affected files before editing. Reconcile intervening changes and ask about conflicts. Apply approved changes with their indexes, decision records and evidence, then reconcile `PROJECT.md` in the same operation. Finish by checking the scoped diff, references and state for consistency. Report checks performed and outstanding gaps. Keep read-only requests free of edits.

## Phase-Specific Instructions

Each phase directory contains a `SDLC.<phase>.md` file. When working in a phase:

1. Read the phase-specific instructions — they extend (not override) this file
2. Consult the decisions index in that phase file before starting work (for the Code phase, decisions indexes are in each component's own `COMPONENT.md` file — `3-code/<component-name>/COMPONENT.md` — not in `SDLC.code.md`)
3. Work within the appropriate phase structure

| Phase | Directory | Focus |
|-------|-----------|-------|
| **Specification** | [`1-spec/`](1-spec/SDLC.spec.md) | Define what to build and why |
| **Design** | [`2-design/`](2-design/SDLC.design.md) | Define how to build it |
| **Code** | [`3-code/`](3-code/SDLC.code.md) | Build it |
| **Deploy** | [`4-deploy/`](4-deploy/SDLC.deploy.md) | Ship and operate it |

### Cross-Skill Artifact Procedures

Any modification to phase artifacts — whether performed inside a skill, during a free-prompt conversation, or as a side effect of any other task — must follow the authoritative procedures for that phase:

- **Specification artifacts** (`1-spec/`): follow the procedures in [`.sdlc/workflows/elicit.md`](.sdlc/workflows/elicit.md) — including traceability rules, status downgrade on modification, index synchronization, bidirectional link maintenance, and Current State tracking.
- **Design artifacts** (`2-design/`): follow the procedures in [`.sdlc/workflows/design.md`](.sdlc/workflows/design.md) — including downstream effect checks, decision recording triggers, requirement coverage verification, and Current State tracking.
- **Code phase task artifacts** (`3-code/tasks.md`): for creating or re-planning tasks, follow the procedures in [`.sdlc/workflows/implementation-plan.md`](.sdlc/workflows/implementation-plan.md) — including phased task grouping, traceability links, and incremental deployability. For task status transitions, follow [`.sdlc/workflows/execute-task.md`](.sdlc/workflows/execute-task.md) — including task list integrity, status propagation to Specification artifacts, and Current State tracking.
- **Component source code** (`3-code/<component-name>/`): follow the procedures in [`.sdlc/workflows/fix.md`](.sdlc/workflows/fix.md) — or [`.sdlc/workflows/execute-task.md`](.sdlc/workflows/execute-task.md) when the change executes a planned task — including decisions application, tests and verification-index maintenance (the component's `verification.md` and the global `3-code/verification.md`, per the Testing Conventions in `3-code/SDLC.code.md`), design-gap handling, and implementation logging.
- **Deploy artifacts** (`4-deploy/`): follow the AI Guidelines and index rules in [`4-deploy/SDLC.deploy.md`](4-deploy/SDLC.deploy.md), through the same skill procedures as component source code (`execute-task` for planned tasks, `fix` for ad-hoc changes).

### Phase Gates

Before creating artifacts in the next phase, check these minimum preconditions. **This table is the single source of truth for gate preconditions** — skills evaluate it directly and must not define their own variants.

| Transition | Precondition | How to verify |
|------------|--------------|---------------|
| Spec → Design | Stakeholders defined | At least one real (non-placeholder) row in `1-spec/stakeholders.md` |
| Spec → Design | At least one requirement Approved | Requirements index in `1-spec/SDLC.spec.md` |
| Spec → Design | Gap analysis fresh, no Critical gaps | `**Gap analysis**:` line in Current State: present in active form, `fresh`, no open Critical issues |
| Design → Code | All design documents drafted | Every document in the Design Documents Index of `2-design/SDLC.design.md` has `**Status**:` `Draft` or `Approved` — not `Stub` |
| Design → Code | Completeness assessment fresh, no Critical findings | `**Completeness assessment**:` line in Current State: present in active form, `fresh`, no open Critical findings |
| Design → Code | Components identified | Per-component directories (each with a `COMPONENT.md`) in `3-code/` |

**Crossing a gate always requires explicit user confirmation** — phase gate advancement is an "always ask" action (see Graduated Safeguards). When all preconditions are met, ask the user to confirm the advancement; when an artifact prerequisite is missing (stakeholders, an approved requirement or drafted design documents), stop and list what is missing. For an unmet assessment precondition, proceed only with explicit acceptance of the gaps and confirmation of the transition. Decomposition establishes the component prerequisite as part of crossing into Code. The crossing is recorded by updating `**Phase**:` in Current State: `design` sets `Design` when the first user-approved design change is applied; `decompose` sets `Code` when the component directories are created (which also satisfies the "components identified" precondition).

There is no gate between Code and Deploy. Deploy activities (deployments, runbooks, infrastructure setup) can happen at any time during the Code phase.

The `validate` skill mechanically verifies these preconditions and the underlying artifact invariants (index synchronization, link resolution, status coherence, assessment freshness against git history).

---

## Artifacts

All project knowledge is captured as structured markdown files alongside the source code. This gives AI agents the full context that human developers would normally carry in their heads or scattered across external tools, and creates a traceability chain from business goals to deployed code.

### Types and locations

| Prefix | Artifact | Location |
|--------|----------|----------|
| `GOAL` | Goals | `1-spec/goals/` |
| `US` | User Stories | `1-spec/user-stories/` |
| `REQ-CLASS` | Requirements | `1-spec/requirements/` |
| `ASM` | Assumptions | `1-spec/assumptions/` |
| `CON` | Constraints | `1-spec/constraints/` |
| `STK` | Stakeholders | `1-spec/stakeholders.md` (rows) |
| `AC` | Acceptance Criteria | inside `REQ-*` files (bullets) |
| `TASK` | Tasks | `3-code/tasks.md` (rows) |
| `DEC` | Decisions | `decisions/` |

### Naming

All artifact IDs use the pattern `PREFIX-kebab-name` — a type prefix followed by a descriptive kebab-case name. The descriptive name **is** the unique identifier (e.g., `DEC-use-postgres`, `REQ-F-search-by-name`). There are no numeric sequences, to avoid ID collisions when working on parallel branches.

Acceptance criteria are sub-artifacts of requirements: each carries a stable `AC-kebab-name` ID unique within its requirement, and is addressed from outside as `REQ-CLASS-name/AC-name` (e.g., `REQ-F-search-by-name/AC-empty-query`) — this is how tests reference the criteria they verify (see Testing Conventions in `3-code/SDLC.code.md`).

### Phase indexes

Every `SDLC.<phase>.md` file contains index tables listing the artifacts in that phase. Each index must include a **File column** with a relative link to the artifact file, so that AI agents can discover the file name and reviewers can navigate easily.

---

## Graduated Safeguards

AI agents operate autonomously within development tasks. For project-level decisions, the framework defines three tiers:

| Tier | When | Agent behavior |
|------|------|----------------|
| **Always ask** | Conflict resolution, design gaps, decision deprecation/supersession, phase gate advancement, framework customization (see `FRAMEWORK.md`) | Stop, present options, wait for user approval |
| **Ask first time, then follow precedent** | Naming conventions, error handling patterns, test structure | Ask once, record the decision, apply consistently afterward |
| **Decide and record** | Routine implementation choices within established patterns | Decide autonomously, record in the appropriate artifact |

When spotting a related issue, potential improvement, or ambiguous situation during a task, **surface it to the user** instead of silently deciding to act or not act.

---

## Decisions

Decisions live in `decisions/`. Each decision has two files:

- **`DEC-kebab-name.md`** — the active record (context, decision, enforcement). Read during normal task execution.
- **`DEC-kebab-name.history.md`** — the trail (alternatives, reasoning, changelog). Read only when evaluating or changing a decision.

Specification, Design and Deploy phase files contain decisions indexes with trigger conditions. Code keeps these indexes in each affected `COMPONENT.md`. A decision may appear in multiple phase indexes.

### How to use decisions during tasks

1. Consult the decisions index in the current phase's `SDLC.<phase>.md`, or in the component's `COMPONENT.md` (`3-code/<component-name>/COMPONENT.md`) when working within a specific component.
2. Follow the File column link to read the relevant `DEC-*.md` file.
3. Apply its enforcement rules.

Do **not** modify `*.history.md` except to append to the changelog.

### Recording, deprecating, or superseding decisions

When a significant decision, pattern, or constraint emerges, record it as a new decision. For the recording procedure, as well as deprecation and supersession, see [`decisions/PROCEDURES.md`](decisions/PROCEDURES.md).

---

## After Making Changes

Evaluate whether to:

1. **Update project instructions within the designated extension regions** if project-wide patterns or architecture change significantly.
2. **Update phase-specific files** (`SDLC.<phase>.md`) within project-owned sections if phase-specific patterns or conventions are established.
3. **Create new instruction files** if a workflow becomes complex enough to need dedicated guidance.

Proactively suggest these updates when relevant.

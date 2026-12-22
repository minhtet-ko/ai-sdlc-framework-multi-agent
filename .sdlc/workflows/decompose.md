# Component Decomposition

You are working at the Design → Code transition, analyzing design artifacts to identify distinct software components, creating per-component directories in the Code phase, and documenting them in the Code phase instructions.

### Phase Validation

Before doing anything else, read the `**Phase**:` field of the `### Current State` subsection in `PROJECT.md`. Then follow the matching case below:

1. **`Not initialized`** — **Stop**, recommend `init`, and do not proceed.

2. **`Specification`** — **Stop**, recommend `elicit` to continue refining specification or `design` to start the design phase, and do not proceed.

3. **`Design`** — decomposition would cross the Design → Code phase gate. Recommend running `validate` first: gate evaluation trusts the assessment lines in Current State, and validation verifies their freshness against the actual git history. Then evaluate the Design → Code preconditions from the Phase Gates table in `SDLC.md` (using its "How to verify" column), except "Components identified" — that precondition is what this skill establishes — and respond based on the results:

   - **If the documents in the Design Documents Index are not all drafted** — design is incomplete. **Stop**, list which documents are still `Stub`, recommend `design` to continue drafting, and do not proceed.
   - **If the documents are drafted but the completeness-assessment precondition is not met** (no assessment, stale, or open Critical findings) — **strongly recommend** running a Completeness Assessment via `design` before decomposition. Proceed only after the user explicitly confirms the phase transition and accepts the remaining gaps.
   - **If all evaluated preconditions are met** — inform the user of any remaining Important/Minor findings (non-blocking) and **ask the user to confirm the advancement to the Code phase** (phase gate advancement is an "always ask" action). Proceed with Setup only after confirmation.

   In every proceed case, the `**Phase**:` field is set to `Code` when the component directories are created (see Current State Tracking) — not at validation time.

4. **`Code`** — components may already exist. **Warn** that reorganizing components can heavily impact downstream tasks and existing code (task assignments, directory structure, imports, build configuration, and deployment pipelines may all need updating). If the user confirms, proceed but flag downstream dependencies that could be affected.

### Setup

1. Read `2-design/SDLC.design.md` (phase instructions, Design Documents Index, decisions index).
2. Read `2-design/architecture.md` — the primary source for component identification.
3. Read every other document listed in the Design Documents Index — interface-describing documents reveal communication boundaries; data-describing documents reveal data ownership.
4. Read `3-code/SDLC.code.md` — understand the current state of the Components section.
5. List existing directories directly under `3-code/`. Identify existing components by `COMPONENT.md`. Read each existing component document, and inspect the target directories for approved components before proposing writes. The root files, phase-support directories, and templates are outside component discovery.
6. Read all the decisions in `decisions/`.

### Component Identification

The goal of this step is to identify parts of the system that benefit from being organized as **separate codebases** — with their own directory tree, dependencies, build toolchain, or test suite. Separating these parts makes it easier to develop, build, and test each one independently, and keeps the repository structure aligned with the system's architectural boundaries.

A **component** is a cohesive unit of software with:

- A defined responsibility boundary
- A communication interface with at least one other component (REST API, SSE, Python class API, file system protocol, message queue, etc.)
- An independently buildable or testable codebase (different language/framework, different build tool, or explicit module boundary)

**Identification heuristics** (apply in order of strength):

1. **Explicit interface boundaries** — If the architecture defines a communication protocol between two parts of the system (HTTP, SSE, Python class API, message queue), each side of the interface is a separate component.
2. **Different technology stacks** — Parts using different languages or frameworks (e.g., Python backend vs. JavaScript frontend) are separate components.
3. **"Standalone" or "modular" declarations** — The architecture may explicitly call out a module as independently usable or having a clean interface boundary.
4. **Distinct build/test toolchains** — Parts with different package managers, test frameworks, or build tools are separate components.

For each identified component, collect:

- **Name**: a short, descriptive identifier (kebab-case, e.g., `backend`, `frontend`, `tts-engine`)
- **Responsibility**: what it does (from the architecture)
- **Technology**: primary language/framework
- **Interfaces**: how it communicates with other components (protocol, direction, summary)
- **Requirements addressed**: which `REQ-*` IDs it covers (from the requirement traceability section of the architecture or from cross-referencing the design)
- **Relevant decisions**: which `DEC-*` apply to this component

### Workflow

#### 1. Present Identified Components

Present the identified components to the user in a table:

| Component | Responsibility | Technology | Interfaces |
|-----------|---------------|------------|------------|
| ... | ... | ... | ... |

For each component, briefly explain which heuristic(s) matched and what evidence from the design artifacts supports the identification.

If any component boundary is ambiguous (e.g., a module could be part of a larger component or independent), present the alternatives and ask the user to decide.

**Wait for user approval** before proceeding. The user may merge, split, rename, or redefine components.

#### 2. Create Component Directories

For each approved component, create `3-code/<component-name>/` and its canonical `COMPONENT.md`. The file's presence identifies a component. When the directory or any target file already exists, read it and retain existing content. Surface collisions or changes to boundaries for approval before editing. Fill in missing files and apply only approved updates to existing component definitions.

Use this structure for `COMPONENT.md`:

```markdown
# <Component Display Name>

**Responsibility**: <one-line summary from architecture>

**Technology**: <primary language/framework and key libraries>

## Boundaries

- <what the component owns and where its responsibility ends>

## Interfaces

- <protocol> with <other-component>: <brief description>

## Requirements Addressed

| File | Type | Priority | Summary |
|------|------|----------|---------|
| [REQ-*](../../1-spec/requirements/REQ-*.md) | ... | ... | ... |

## Relevant Decisions

| File | Title | Trigger |
|------|-------|---------|
| [DEC-*](../../decisions/DEC-*.md) | ... | ... |

## Local Rules

- <component-specific rules, when known>
```

Create both native entry files in each component directory, `CLAUDE.md` and `AGENTS.md`. In each new file, use this same pointer. Preserve existing local instructions and merge a missing pointer if needed.

```markdown
# Component instructions

Read and follow [COMPONENT.md](COMPONENT.md) before working in this component. Consult its Relevant Decisions table and read applicable decision records.
```

Alongside `COMPONENT.md`, create the component's **verification index** at `3-code/<component-name>/verification.md`:

```markdown
# Verification Index — <Component Display Name>

Maps requirements and acceptance criteria to the automated tests of this component that verify them. Structure and maintenance rules: see Testing Conventions in [`../SDLC.code.md`](../SDLC.code.md).

| Requirement | AC | Test | Kind | Added |
|-------------|----|------|------|-------|
```

Preserve an existing verification index with its rows. A new index starts empty — rows are added during implementation (`execute-task`, `fix`) in the same operation as test changes.

Do **not** move or restructure existing files in `2-design/`. The shared design documents remain in their phase directory. Component directories in `3-code/` supplement them with component-specific focus.

#### 3. Update 3-code/SDLC.code.md

Remove any placeholder, then add or update entries in the `## Components` section by directory path. Keep one entry per discovered component, preserve previously indexed components and their content, and apply only approved changes. Use this format:

```markdown
### <Component Display Name>

- **Directory**: [`<component-name>/`](<component-name>/)
- **Instructions**: [`COMPONENT.md`](<component-name>/COMPONENT.md)
- **Technology**: <primary language/framework>
- **Responsibility**: <one-line summary from architecture>
```

Keep the section concise — it is a navigation aid, not a design document.

#### 4. Next Step Guidance

After the component structure is created and `SDLC.code.md` is updated, inform the user that the next step is **implementation planning** via `implementation-plan`. This skill reads the design artifacts and component definitions to produce a phased sequence of short development tasks in `3-code/tasks.md`, each phase ending with a deployable or testable system.

### Interaction Style

- Present all identified components at once (they are closely related) — do not ask one at a time.
- Wait for user approval before creating any directories or files.
- After creating the structure, summarize what was done and ask the user if any adjustments are needed.

### Current State Tracking

After creating the approved component structure, reconcile `### Current State` in `PROJECT.md` following the Current State Protocol in `SDLC.md`.

- On the approved Design → Code transition, set `**Phase**: Code`, update `**Summary**:` to note the transition, and convert `**Completeness assessment**:` to its passed form, recording any accepted findings.
- Update `**Components**:` in place with the comma-separated names of all indexed component directories. When already in Code, retain the existing phase, passed assessment, and task progress, and revise the summary only if component changes make it inaccurate. An unchanged rerun leaves all files unchanged.


### Rules

- **Read-before-write**: always read existing files before proposing changes.
- **Do not move existing files**: design documents remain at the `2-design/` top level.
- **Only create skeleton directories**: the workflow creates each approved component directory under `3-code/` with `COMPONENT.md`, both native entry files, and a verification index. Actual source code, build configuration, and test scaffolding are added during implementation.
- **Preserve existing content**: when updating `SDLC.code.md`, do not remove or modify content outside the sections this skill manages.
- **User approval required**: present identified components and wait for explicit approval before writing any files.

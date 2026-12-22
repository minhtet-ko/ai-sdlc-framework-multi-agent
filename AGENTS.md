# Codex Project Instructions

1. Read [`SDLC.md`](SDLC.md) for framework rules and [`PROJECT.md`](PROJECT.md) for the project overview and current state.
2. Select the workflow that matches the user's request, including requests phrased in natural language. If a native skill is unavailable, read its matching `.sdlc/workflows/<slug>.md` directly. Carry the complete request into the selected workflow.
3. Read the relevant phase instructions and decision indexes. Explicitly read `3-code/<component>/COMPONENT.md` for every affected component, even when working from the repository root. Read applicable decision records before acting. Resolve repository paths from the root.

| Request | Skill |
|---------|-------|
| Initialize or reconfigure the project | `$sdlc-init` |
| Elicit specification artifacts or analyze specification gaps | `$sdlc-elicit` |
| Draft or revise the design or assess design completeness | `$sdlc-design` |
| Identify components and set up their directories | `$sdlc-decompose` |
| Create or revise the phased task plan | `$sdlc-implementation-plan` |
| Execute the next planned task or a task the user specified | `$sdlc-execute-task` |
| Apply an unplanned change or fix | `$sdlc-fix` |
| Report project status | `$sdlc-status` |
| Validate artifact and state consistency | `$sdlc-validate` |

## Project Instructions

<!-- BEGIN PROJECT INSTRUCTIONS -->
<!-- END PROJECT INSTRUCTIONS -->

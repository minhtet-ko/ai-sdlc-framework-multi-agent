---
name: SDLC-init
description: Guided project initialization for the AI SDLC Framework. Use when setting up a new project or re-configuring an existing one. Sets the project description in CLAUDE.md so AI agents have the right context from the start, and records the framework origin (source repository and commit) in Current State.
---

## Instructions

You are guiding the user through the initial setup of a new project based on the AI SDLC Framework, interactively configuring the project description and metadata.

### Workflow

1. **Read** the current `## Project Overview` section in `CLAUDE.md`. If it already contains a real description (not just placeholder text), show it to the user and ask whether they want to replace or refine it.
2. **Ask** the user to describe their project: what it does and what problem it solves. As an alternative, offer to auto-generate a summary from the repository name. Do not ask for technology stack or architectural details — those belong in later phases.
3. **Write** a concise project description optimized for AI agent consumption. Replace the **entire** `## Project Overview` section content (everything between the `## Project Overview` heading and the `### Current State` subheading), not just the placeholder comment.
4. **Determine the framework origin** — skip if `### Current State` already has a `**Framework**:` line (keep it unchanged):
   1. Read the message of the repository's first commit (`git log --max-parents=0 --format=%s HEAD`) and look for the `<owner>/<repo>@<commit>` pattern that the framework's Quick Start instructs to record there at instantiation.
   2. If not found, ask the user for the framework repository and commit. Hints for recovering it: the shell history of the instantiation, degit's local cache (`~/.degit/github/<owner>/<repo>/map.json`, reliable only if the framework was not fetched again since), or comparing the project's framework files against the framework repository's history.
   3. If unrecoverable, use `unknown (not recorded at instantiation)`.
5. **Update `### Current State`** following the Current State Protocol in `CLAUDE.md`:
   - If `**Phase**:` is `Not initialized`, rewrite the section to `**Phase**: Specification` plus a `**Summary**:` noting that the project has been initialized and Specification elicitation has not started yet.
   - If the project had already advanced past initialization (re-configuration of an existing project), keep the existing `**Phase**:` and status lines — update only the `**Summary**:` if the new description makes it inaccurate.
   - Add the `**Framework**:` line with the value determined in step 4 (unless it already existed).
6. **Confirm** — show the user the final text that was written.

### Rules

- If the user wants to skip, leave the section unchanged.
- Write content optimized for AI agent consumption: clear, structured, factual.
- Do not modify any file structure, templates, or procedures — only fill in project-specific content.

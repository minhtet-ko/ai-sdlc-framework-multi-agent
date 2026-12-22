# Getting started

For a new project, export from a checkout with `python3 tools/export.py DEST`, where DEST does not exist. For a tagged release, first check out the desired published tag; the current candidate has no published tag yet. See the [README](../README.md) for an example.

For manual copying, copy `.gitignore`, `SDLC.md`, `PROJECT.md`, `CLAUDE.md`, `AGENTS.md`, `FRAMEWORK.md`, the four numbered phase directories, `decisions/`, and the hidden `.sdlc/`, `.claude/` and `.agents/` directories. Remove `.claude/skills/SDLC-release/` if present. Do not copy `.git/`, tests, CI, the implementation tracker, maintainer documentation or release tooling. Consult the manifest for ownership and exclusions. Preserve applicable license and attribution notices.

Check that each adapter has nine project skills, the release skill is absent, `3-code/tasks.md` has no sample tasks, and shared workflow files are intact. Initialize a repository, review the files and start `init` in your chosen client. Existing projects should use the [migration guide](migration.md) instead.

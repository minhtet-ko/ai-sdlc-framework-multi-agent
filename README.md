# AI SDLC Framework

A repository-based process for specification, design, implementation and deployment with AI assistance. This multi-agent fork builds on [pangon/ai-sdlc-framework](https://github.com/pangon/ai-sdlc-framework) v1.0.0. See [NOTICE](NOTICE) and [CONTRIBUTORS](CONTRIBUTORS.md) for attribution. Shared rules, workflows and project state give agents a common source of context across sessions.

This is a **2.0.0-rc.1 candidate**, not a published release. Native discovery passed in both clients. Both handoff scenarios passed after review and corrections. Verify saved state and actual test output when switching clients. Use one writer at a time for shared indexes.

## Adoption

For a new project, obtain a source checkout and run `python3 tools/export.py DEST` from its root, with `DEST` a new directory. The export includes hidden adapter directories and excludes maintainer-only material, including the release skill. Review the result before starting work. It contains blank project templates, not sample tasks.

Use the candidate branch for evaluation. After v2.0.0 is published, check out that tag instead.

```sh
git clone https://github.com/minhtet-ko/ai-sdlc-framework-multi-agent.git framework-source
cd framework-source
git checkout feature/multi-agent-support  # candidate branch today; use v2.0.0 after release
python3 tools/export.py ../my-project
```

Alternatively, manually copy the project files, including `.sdlc/`, `.claude/` and `.agents/`, into a new folder. Follow [getting started](docs/getting-started.md) for the explicit file list and exclusions. For an existing v1 project, follow the [migration guide](docs/migration.md); do not overwrite project data with a fresh export.

Open the resulting project in your agent and start with `init`. The user approves phase transitions and remains responsible for reviewing changes. Project state lives in [PROJECT.md](PROJECT.md), shared rules in [SDLC.md](SDLC.md), and ownership in [FRAMEWORK.md](FRAMEWORK.md).

## Workflows

| Purpose | Claude Code | Codex skill |
| --- | --- | --- |
| Initialize | `/SDLC-init` | `$sdlc-init` |
| Elicit requirements | `/SDLC-elicit` | `$sdlc-elicit` |
| Design | `/SDLC-design` | `$sdlc-design` |
| Decompose components | `/SDLC-decompose` | `$sdlc-decompose` |
| Plan implementation | `/SDLC-implementation-plan` | `$sdlc-implementation-plan` |
| Execute a task | `/SDLC-execute-task` | `$sdlc-execute-task` |
| Fix an issue | `/SDLC-fix` | `$sdlc-fix` |
| Report status | `/SDLC-status` | `$sdlc-status` |
| Validate consistency | `/SDLC-validate` | `$sdlc-validate` |

The wrappers refer to the same procedures under `.sdlc/workflows/`. Both clients discovered the nine skills in local tests. See the [verification report](docs/verification.md) for the tested versions and remaining checks. See [Claude](docs/claude.md), [Codex](docs/codex.md), [file-only ChatGPT](docs/chatgpt.md), and [adapter authoring](docs/adapter-author.md).

The project progresses through Specification, Design and Code, with deployment guidance in `4-deploy/`. Requirements, decisions, verification and task progress remain in the repository. See [RATIONALE.md](RATIONALE.md) for the design rationale.

Licensed under [Apache 2.0](LICENSE); contributions are covered by [CONTRIBUTING.md](CONTRIBUTING.md).

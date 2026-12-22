"""Populate disposable exports of upstream v1.0.0 with synthetic project data."""
from pathlib import Path


def populate(root: Path, phase: str) -> None:
    """Populate an already exported v1 tree through the requested phase."""
    phases = ("Not initialized", "Specification", "Design", "Code")
    if phase not in phases:
        raise ValueError(f"Unknown phase: {phase}")
    root = Path(root)
    if phase == "Not initialized":
        return

    def write(path: str, content: str) -> None:
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    def insert(path: str, marker: str, text: str) -> None:
        target = root / path
        content = target.read_text(encoding="utf-8")
        if marker not in content:
            raise ValueError(f"Missing marker in {path}: {marker}")
        target.write_text(content.replace(marker, text + marker, 1), encoding="utf-8")

    state = f"**Phase**: {phase}\n\n**Summary**: Synthetic reading-list project.\n\n**Spec artifacts**: stakeholders, goal and requirement\n"
    if phase in ("Design", "Code"):
        state += "**Gap analysis**: 2026-01-01 — passed: no issues\n**Design documents**: architecture drafted\n"
    if phase == "Code":
        state += "**Completeness assessment**: 2026-01-02 — passed: no issues\n**Components**: api, web\n**Implementation plan**: created 2026-01-03 — 1 phases, 2 tasks\n**Task progress**: 1/2 tasks done — currently in Phase 1 (Reading list)\n"
    target = root / 'CLAUDE.md'
    content = target.read_text(encoding='utf-8')
    start = content.index('**Phase**: Not initialized')
    end = content.index('\n---', start)
    target.write_text(content[:start] + state + content[end:], encoding='utf-8')
    write('AGENTS.md', '# Local instructions\n\nPreserve the synthetic reading-list conventions.\n')
    write('.claude/skills/local/SKILL.md', '---\nname: local\ndescription: Local reading-list procedure\n---\n\nReview local conventions.\n')
    write('1-spec/goals/GOAL-save-books.md', '# GOAL-save-books\n\nStatus: Approved\n\nReaders can save books.\n')
    write('1-spec/requirements/REQ-F-save-book.md', '# REQ-F-save-book\n\nStatus: Approved\n\nSource: GOAL-save-books\n\n- AC-save: A reader can save a book.\n')
    insert('1-spec/CLAUDE.spec.md', '<!-- Add rows as goals are created.', '| [GOAL-save-books](goals/GOAL-save-books.md) | STK-reader | Must | Approved | Save books |\n')
    insert('1-spec/CLAUDE.spec.md', '<!-- Add rows as requirements are created.', '| [REQ-F-save-book](requirements/REQ-F-save-book.md) | Functional | GOAL-save-books | Must | Approved | Save a book |\n')
    stakeholders = root / '1-spec/stakeholders.md'
    write('1-spec/stakeholders.md', '\n'.join(
        '| STK-reader | Reader | Reads books | Save books | High |' if line.startswith('| STK-placeholder') else line
        for line in stakeholders.read_text().splitlines()) + '\n')
    write('1-spec/constraints/CON-local-only.md', '# CON-local-only\n\n**Status**: Active\n\nNo external services.\n')
    insert('1-spec/CLAUDE.spec.md', '<!-- Add rows as constraints are created.',
           '| [CON-local-only](constraints/CON-local-only.md) | Technical | Active | Local storage only |\n')
    if phase == 'Specification':
        return
    write('2-design/architecture.md', '# Architecture\n\n**Status**: Draft\n\nThe web client calls the API to save books (REQ-F-save-book).\n')
    write('decisions/DEC-local-storage.md', '# DEC-local-storage\n\nStatus: Active\n\nStore reading-list data locally.\n')
    write('decisions/DEC-local-storage.history.md', '# DEC-local-storage history\n\n2026-01-02: Chose local storage for the synthetic project.\n')
    design = root / '2-design/CLAUDE.design.md'
    design.write_text(design.read_text().replace('| Stub |', '| Draft |') +
                      '\n| [DEC-local-storage](../decisions/DEC-local-storage.md) | Local storage | Saving a book |\n')
    if phase == 'Design':
        return
    for component in ('api', 'web'):
        write(f'3-code/{component}/CLAUDE.md', f'# {component} component\n\nResponsibility: {component} for REQ-F-save-book. Follow DEC-local-storage.\n')
        write(f'3-code/{component}/verification.md', '# Verification\n\n| Requirement | AC | Test | Kind | Added |\n|---|---|---|---|---|\n')
    insert('3-code/tasks.md', '<!-- Add one section per component', '| TASK-save-api | Save book API | P1 | Done | REQ-F-save-book | - | 2026-01-04 | Verified locally |\n| TASK-save-web | Save book UI | P1 | Todo | REQ-F-save-book | TASK-save-api | 2026-01-04 | - |\n\n')
    write('3-code/implementation-log/TASK-save-api.md', '# TASK-save-api\n\n2026-01-04: Implemented synthetic API task; local check passed.\n')
    insert('3-code/CLAUDE.code.md', '<!-- Add an entry for each component/codebase -->',
           '- [api](api/CLAUDE.md)\n- [web](web/CLAUDE.md)\n')
    write('3-code/api/check.py', '# Verifies: REQ-F-save-book AC-save\ndef test_save():\n    assert "book" in ["book"]\n')
    with (root / '3-code/api/verification.md').open('a') as table:
        table.write('| [REQ-F-save-book](../../1-spec/requirements/REQ-F-save-book.md) | AC-save | 3-code/api/check.py::test_save | Automated | 2026-01-04 |\n')

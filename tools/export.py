"""Create a project from a pristine distribution, never from a working project."""
import argparse
from pathlib import Path
from shutil import copyfile

ROOT = Path(__file__).resolve().parents[1]
SLUGS = "init elicit design decompose implementation-plan execute-task fix status validate".split()
SHARED = "constraint-tension-check design-gap-procedure dev-environment-evaluation implementation-log-rules".split()
PHASES = {f"{i}-{name}/CLAUDE.{name}.md": f"{i}-{name}/SDLC.{name}.md"
          for i, name in enumerate(("spec", "design", "code", "deploy"), 1)}
FILES = set("""
.gitignore AGENTS.md CLAUDE.md FRAMEWORK.md PROJECT.md SDLC.md
1-spec/stakeholders.md 2-design/_template.md 2-design/architecture.md
3-code/implementation-log/_fix_template.md 3-code/implementation-log/_template.md
3-code/tasks.md 3-code/verification.md 4-deploy/infrastructure/README.md
4-deploy/runbooks/_template.md 4-deploy/scripts/README.md
decisions/PROCEDURES.md decisions/_template.history.md decisions/_template.md
""".split()) | set(PHASES.values())
FILES.update(f"1-spec/{name}/_template.md" for name in
             ("assumptions", "constraints", "goals", "requirements", "user-stories"))
FILES.update(f".sdlc/shared/{name}.md" for name in SHARED)
for slug in SLUGS:
    FILES.update((f".sdlc/workflows/{slug}.md", f".agents/skills/sdlc-{slug}/SKILL.md",
                  f".claude/skills/SDLC-{slug}/SKILL.md"))


def export(dest, root=ROOT):
    if "**Phase**: Not initialized" not in (root / "PROJECT.md").read_text():
        raise ValueError("Expected an uninitialized framework checkout")
    for name in sorted(FILES):
        source = root / name
        if not source.is_file() or source.resolve() != root.resolve() / name:
            raise ValueError(f"Missing or linked source: {name}")
    dest.mkdir(parents=True, exist_ok=False)
    for name in sorted(FILES):
        (dest / name).parent.mkdir(parents=True, exist_ok=True)
        copyfile(root / name, dest / name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    export(parser.parse_args().destination)

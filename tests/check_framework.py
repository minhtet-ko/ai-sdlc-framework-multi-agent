"""Offline structural checks. Use the validate workflow for semantic review."""
import argparse
import fnmatch
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from export import FILES, ROOT, SHARED, SLUGS


def check(root):
    errors = []

    def expect(condition, name, reason):
        if not condition:
            errors.append(f"{name}: {reason}")

    docs = {}
    for name in sorted(FILES):
        path = root / name
        expect(path.is_file(), name, "missing project file")
        if path.is_file():
            docs[name] = path.read_text()
    manifest = docs.get("FRAMEWORK.md", "")
    patterns = [p for row in manifest.splitlines() if row.startswith("|")
                for p in re.findall(r"`([^`]+)`", row.split("|")[1])]
    for name, body in docs.items():
        expect(any(fnmatch.fnmatchcase(name, p) for p in patterns), name, "missing manifest entry")
        expect(body.splitlines().count("### Current State") == int(name == "PROJECT.md"),
               name, "expected a single live state in PROJECT.md")
        # An adopted project owns its seeded documents, including old examples.
        if name in {"2-design/architecture.md", "4-deploy/infrastructure/README.md"} and not (root / "tools/export.py").exists():
            continue
        if name.startswith((".sdlc/", "1-spec/", "2-design/", "3-code/", "4-deploy/", "decisions/")):
            expect(not re.search(r"CLAUDE\.(spec|design|code|deploy)\.md|/SDLC-[a-z]|\.claude/skills/", body),
                   name, "legacy reference in shared procedure")
        # Ignore example placeholders, HTML comments and fenced samples.
        prose = re.sub(r"<!--.*?-->|^\x60{3}.*?^\x60{3}", "", body, flags=re.S | re.M)
        prose = re.sub(r"`[^`\n]*`", "", prose)
        for link in re.findall(r"\]\(([^)\s]+)\)", prose):
            path = link.split("#")[0]
            if not path or "kebab-name" in path or ":" in path or any(c in path for c in "<>{}*"):
                continue
            expect((root / name).parent.joinpath(path).exists(), name, f"broken link {path}")
    if (root / "tools/release_guard.py").is_file():
        for folder, expected in (("workflows", SLUGS), ("shared", SHARED)):
            names = {path.stem for path in (root / ".sdlc" / folder).glob("*.md")}
            expect(names == set(expected), folder, "distribution differs from export list")
    for entry in ("AGENTS.md", "CLAUDE.md"):
        for token in ("PROJECT.md", "SDLC.md", "COMPONENT.md", "BEGIN PROJECT INSTRUCTIONS", "END PROJECT INSTRUCTIONS"):
            expect(token in docs.get(entry, ""), entry, f"missing {token}")
    for prefix in (".claude/skills/SDLC-", ".agents/skills/sdlc-"):
        for slug in SLUGS:
            skill = prefix.split("/")[-1] + slug
            name = f"{prefix}{slug}/SKILL.md"
            body = docs.get(name, "")
            expect(body.startswith(f"---\nname: {skill}\ndescription: ") and "\n---\n" in body[4:],
                   name, "invalid skill metadata")
            targets = set(re.findall(r"\.sdlc/workflows/([\w-]+)\.md", body))
            expect(targets == {slug}, name, "wrong workflow target")
        for path in root.glob(prefix + "*"):
            if path.name == "SDLC-release" and (root / "tools/release_guard.py").exists():
                continue
            expect(path.name in {prefix.split("/")[-1] + slug for slug in SLUGS},
                   path.name, "unexpected reserved skill")
    state = docs.get("PROJECT.md", "")
    expect(len(re.findall(r"^\*\*Summary\*\*: .+", state, re.M)) == 1,
           "PROJECT.md", "expected one Summary")
    phases = re.findall(r"^\*\*Phase\*\*: (.*)$", state, re.M)
    expect(len(phases) == 1 and phases[0] in ("Not initialized", "Specification", "Design", "Code"),
           "PROJECT.md", "invalid Phase")
    components = re.search(r"^\*\*Components\*\*: (.*)$", state, re.M)
    expected = set(map(str.strip, components[1].split(","))) if components else set()
    found = {p.parent.name for p in root.glob("3-code/*/COMPONENT.md")}
    expect(expected == found, "PROJECT.md", "component list disagrees with COMPONENT.md discovery")
    for component in found:
        for file in ("CLAUDE.md", "AGENTS.md", "verification.md"):
            path = f"3-code/{component}/{file}"
            expect((root / path).is_file(), path, "missing component file")
    rows = re.findall(r"^\|\s*(TASK-[\w-]+)\s*\|([^\n]+)", docs.get("3-code/tasks.md", ""), re.M)
    expect(len(rows) == len(dict(rows)), "3-code/tasks.md", "duplicate task ID")
    dependencies = {}
    for task, fields in rows:
        columns = [field.strip() for field in fields.split("|")]
        if len(columns) < 7:
            errors.append(f"3-code/tasks.md: incomplete row {task}")
            continue
        dependencies[task] = set(re.findall(r"TASK-[a-z0-9-]+", columns[4]))
    for task, deps in dependencies.items():
        missing = deps - dependencies.keys()
        expect(not missing, "3-code/tasks.md", f"{task} has unknown dependencies {sorted(missing)}")
    remaining = set(dependencies)
    while remaining:
        ready = {task for task in remaining if not dependencies[task] & remaining}
        if not ready:
            errors.append(f"3-code/tasks.md: cyclic dependency blocks {sorted(remaining)}")
            break
        remaining -= ready
    progress = re.search(r"^\*\*Task progress\*\*: (\d+)/(\d+)", state, re.M)
    if progress:
        done = sum(bool(re.search(r"\|\s*Done\s*\|", row)) for _, row in rows)
        expect((done, len(rows)) == tuple(map(int, progress.groups())), "PROJECT.md", "task counts disagree")
    planned = re.search(r"^\*\*Implementation plan\*\*: .*?, (\d+) tasks?", state, re.M)
    if planned:
        expect(int(planned[1]) == len(rows), "PROJECT.md", "implementation plan count disagrees")
    index = docs.get("1-spec/SDLC.spec.md", "")
    for folder in ("goals", "requirements", "constraints", "assumptions", "user-stories"):
        for path in (root / "1-spec" / folder).glob("*.md"):
            if not path.name.startswith("_"):
                link = f"]({folder}/{path.name})"
                matching = [line for line in index.splitlines() if line.startswith("|") and link in line]
                expect(len(matching) == 1, path.name, "expected one index row")
                if folder == "requirements" and len(matching) == 1:
                    status = re.search(r"^(?:\*\*Status\*\*|Status):[ \t]*(.+)$", path.read_text(), re.M)
                    if status:
                        cells = [c.strip() for c in matching[0].split("|")]
                        expect(len(cells) > 5 and cells[5] == status[1].strip(), path.name,
                               "requirement status disagrees with specification index")
    return errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?", default=ROOT)
    errors = check(parser.parse_args().root.resolve())
    if errors:
        sys.exit("\n".join(errors))
    print(f"Checked {len(FILES)} distribution files and {len(SLUGS)} workflow pairs.")

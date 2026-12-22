"""Rehearse a v1 migration in a new directory. The input is never edited."""
import argparse
import difflib
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from export import FILES, PHASES, ROOT, export

BASE = "5299e5c1bdde158669410ad49aec04f83e8091c2"
SKIP = {"README.md", "RATIONALE.md", "CHANGELOG.md", "CONTRIBUTING.md",
        "CONTRIBUTORS.md", "LICENSE", "NOTICE", ".claude/skills/SDLC-release/SKILL.md"}


def baseline():
    names = subprocess.check_output(["git", "ls-tree", "-r", "--name-only", BASE],
                                    cwd=ROOT, text=True).splitlines()
    return {name: subprocess.check_output(["git", "show", f"{BASE}:{name}"], cwd=ROOT)
            for name in names if name not in SKIP}


def merge(name, local, original, target):
    if local == original or local == target:
        return target
    if original == target:
        return local
    # Git treats adjacent changes as conflicting, e.g. a project status row
    # followed immediately by a revised framework comment. Replay edits only
    # when every affected base line is still identical in the target.
    base, new = original.splitlines(True), target.splitlines(True)
    current = local.splitlines(True)
    matching = difflib.SequenceMatcher(None, base, new, autojunk=False).get_matching_blocks()
    edits = []
    for op, a, b, i, j in difflib.SequenceMatcher(None, base, current, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        offsets = {block.b - block.a for block in matching if block.size
                   and block.a <= a <= b <= block.a + block.size}
        if len(offsets) != 1:
            break
        offset = offsets.pop()
        edits.append((a + offset, b + offset, current[i:j]))
    else:
        for a, b, lines in reversed(edits):
            new[a:b] = lines
        return b"".join(new)
    with tempfile.TemporaryDirectory() as temp:
        paths = [Path(temp) / n for n in ("local", "original", "target")]
        for p, content in zip(paths, (local, original, target)):
            p.write_bytes(content)
        result = subprocess.run(["git", "merge-file", "-p", *paths], capture_output=True)
        if result.returncode:
            raise ValueError(f"Review overlapping local and framework changes in {name}")
        return result.stdout


SEEDED = {".gitignore", "2-design/architecture.md", "4-deploy/infrastructure/README.md"}
BEGIN = b"<!-- BEGIN PROJECT INSTRUCTIONS -->"
END = b"<!-- END PROJECT INSTRUCTIONS -->"


def extend(template, custom, name):
    if not custom:
        return template
    if (template.count(BEGIN) != 1 or template.count(END) != 1
            or template.index(BEGIN) >= template.index(END)
            or BEGIN in custom or END in custom
            or re.search(rb"(?m)^### Current State\s*$", custom)):
        raise ValueError(f"Review conflicting project instructions in {name}")
    return template.replace(END, custom + b"\n" + END)


def split_root(local, original):
    pattern = rb"(?ms)^## Project Overview\r?\n.*?(?=^---\s*\n## Current State Protocol)"
    sections = re.findall(pattern, local)
    if len(sections) != 1 or len(re.findall(rb"(?m)^### Current State\s*$", local)) != 1:
        raise ValueError("Review missing or ambiguous project state in CLAUDE.md")
    # Move additions only. An edit to existing rules needs a human merge.
    base = re.sub(pattern, b"", original).splitlines()
    lines = re.sub(pattern, b"", local).splitlines()
    extra = []
    for op, _, _, i, j in difflib.SequenceMatcher(None, base, lines, autojunk=False).get_opcodes():
        if op == "insert":
            extra.extend(lines[i:j])
        elif op != "equal":
            raise ValueError("Review custom CLAUDE.md rules outside Project Overview")
    return sections[0], b"\n".join(extra)


def update_links(dest, moves):
    # Scope changes to relative Markdown links and exact code paths in active
    # artifacts. Never rewrite free text, seeded files, logs or histories.
    paths = set(PHASES.values()) | {"PROJECT.md", "3-code/tasks.md", "3-code/verification.md"}
    for old, new in moves.items():
        if old.startswith("3-code/") and new.endswith("/COMPONENT.md"):
            paths.add(new)
            verification = Path(new).with_name("verification.md")
            if (dest / verification).is_file():
                paths.add(verification.as_posix())
    for pattern in ("1-spec/goals/GOAL-*.md", "1-spec/user-stories/US-*.md",
                    "1-spec/requirements/REQ-*.md", "1-spec/assumptions/ASM-*.md",
                    "1-spec/constraints/CON-*.md", "2-design/*.md", "decisions/DEC-*.md",
                    "4-deploy/runbooks/*.md"):
        paths.update(p.relative_to(dest).as_posix() for p in dest.glob(pattern) if p.is_file())
    for name in paths - SEEDED:
        if name.endswith(".history.md"):
            continue
        path = dest / name

        def replace(match):
            prefix, value = match.groups()
            resolved = os.path.normpath(os.path.join(os.path.dirname(name), value))
            target = moves.get(resolved)
            if not target and prefix == "`":
                target = moves.get(value)
            if target:
                return prefix + value[:-len(Path(value).name)] + Path(target).name
            return match.group()

        before = path.read_bytes()
        after = re.sub(r"(\]\(|`)([^\s`#()?]*CLAUDE(?:\.\w+)?\.md)(?=[`#)?])",
                       replace, before.decode()).encode()
        if after != before:
            path.write_bytes(after)


def transform(src, dest, old):
    distribution = dest.parent / "distribution"
    export(distribution)
    for name in FILES - old.keys():
        if (src / name).exists() and name != "AGENTS.md":
            raise ValueError(f"Target path already exists: {name}")
    for name in old:
        if not (src / name).is_file():
            raise ValueError(f"Missing v1 file: {name}")
    shutil.copytree(src, dest, ignore=lambda directory, names: {".git"} if Path(directory) == src else set())
    for name in FILES - old.keys() - set(PHASES.values()):
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            shutil.copyfile(distribution / name, target)
    for name, original in old.items():
        path = dest / name
        local = path.read_bytes()
        if name == "CLAUDE.md":
            overview, custom = split_root(local, original)
            if local != original:
                (dest / "PROJECT.md").write_bytes(overview)
            shutil.copymode(path, dest / "PROJECT.md")
            path.write_bytes(extend((distribution / name).read_bytes(), custom, name))
        elif name.startswith(".claude/") or name == "FRAMEWORK.md":
            if local != original:
                raise ValueError(f"Modified framework file: {name}")
            if name in FILES:
                shutil.copyfile(distribution / name, path)
            else:
                path.unlink()
        elif name not in SEEDED:
            new = PHASES.get(name, name)
            merged = merge(name, local, original, (distribution / new).read_bytes())
            if local != merged:
                path.write_bytes(merged)
            if name != new:
                path.rename(dest / new)
    if (src / "AGENTS.md").is_file():
        template = (distribution / "AGENTS.md").read_bytes()
        (dest / "AGENTS.md").write_bytes(extend(template, (src / "AGENTS.md").read_bytes(), "AGENTS.md"))
    moves = PHASES.copy()
    for directory in (dest / "3-code").iterdir():
        if not directory.is_dir() or directory.name == "implementation-log":
            continue
        component = directory / "CLAUDE.md"
        new = directory / "COMPONENT.md"
        if new.exists():
            raise ValueError(f"Component conflict: {directory.name}")
        if not component.is_file():
            continue
        moves[component.relative_to(dest).as_posix()] = new.relative_to(dest).as_posix()
        component.rename(new)
        for adapter in ("CLAUDE.md", "AGENTS.md"):
            path = directory / adapter
            custom = path.read_bytes() if path.exists() else b""
            instructions = f"Read [root instructions](../../{adapter}) and [component rules](COMPONENT.md) before work.\n\n"
            path.write_bytes(instructions.encode() + custom)
    update_links(dest, moves)


def migrate(src, dest):
    if src.is_symlink() or dest.is_symlink():
        raise ValueError("Choose unlinked source and destination paths")
    src, dest = src.resolve(), dest.resolve()
    if (src / ".claude/skills/SDLC-release").exists():
        raise ValueError("Remove the maintainer release skill from the project copy first")
    for p in src.rglob("*"):
        if p.name == ".git" and p.parent != src:
            raise ValueError(f"Review nested repository before migration: {p}")
        if p.is_symlink() or not (p.is_file() or p.is_dir()):
            raise ValueError(f"Review linked or special path before migration: {p}")
    stamp = (src / "FRAMEWORK.md").read_text().splitlines()
    versions = [line for line in stamp if line.startswith("**Version**:")]
    if versions == [(ROOT / "FRAMEWORK.md").read_text().splitlines()[2]]:
        if (any(not (src / name).is_file() for name in FILES)
                or any((src / name).exists() for name in PHASES)
                or (src / "PROJECT.md").read_text().splitlines().count("### Current State") != 1):
            raise ValueError("Incomplete migration. Review project files.")
        return "Already migrated. No changes."
    if versions != ["**Version**: pangon/ai-sdlc-framework@1.0.0"]:
        raise ValueError("Expected a v1.0.0 project")
    if dest.exists() or src in dest.parents:
        raise ValueError("Choose a new destination outside the source")
    old = baseline()
    for pattern in (".agents/skills/sdlc-*", ".claude/skills/SDLC-*"):
        for path in src.glob(pattern):
            if (path / "SKILL.md").relative_to(src).as_posix() not in old:
                raise ValueError(f"Reserved skill name: {path}")
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        stage = Path(temp) / "project"
        transform(src, stage, old)
        stage.rename(dest)
    return "Created a separate migration candidate. Review all differences before adoption."


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    print(migrate(args.source, args.destination))

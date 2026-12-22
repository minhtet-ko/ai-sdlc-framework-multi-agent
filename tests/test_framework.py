import shutil
import tempfile
import unittest
from pathlib import Path

from check_framework import check, ROOT, FILES
from export import export
from fixtures.build import populate
from migrate import baseline, migrate
from release_guard import check as guard, FORK


def snapshot(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}


class FrameworkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old = baseline()

    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.base = Path(work.name)
        self.dest = self.base / "project"

    def fixture(self, phase):
        src = self.base / phase
        for name, data in self.old.items():
            path = src / name
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes(data)
        populate(src, phase)
        return src

    def test_manual_and_tool_exports_match(self):
        manual = self.base / "manual"
        manual.mkdir()
        for name in (".gitignore", "SDLC.md", "AGENTS.md", "CLAUDE.md", "PROJECT.md", "FRAMEWORK.md"):
            shutil.copyfile(ROOT / name, manual / name)
        for name in (".agents", ".sdlc", ".claude", "decisions", "1-spec", "2-design", "3-code", "4-deploy"):
            shutil.copytree(ROOT / name, manual / name, ignore=shutil.ignore_patterns(
                "SDLC-release", "settings.local.json", ".DS_Store"))
        export(self.dest)
        self.assertEqual(snapshot(manual).keys(), FILES)
        self.assertEqual(snapshot(manual), snapshot(self.dest))
        self.assertEqual(check(self.dest), [])
        with self.assertRaises(FileExistsError):
            export(self.dest)

    def test_release_guard(self):
        urls = [f"https://github.com/{FORK}.git"]
        guard(ROOT, urls)
        with self.assertRaises(ValueError):
            guard(ROOT, urls + ["https://github.com/pangon/ai-sdlc-framework.git"])
        export(self.dest)
        release = ".claude/skills/SDLC-release"
        shutil.copytree(ROOT / release, self.dest / release)
        with self.assertRaises(ValueError):
            guard(self.dest, urls)
        self.assertTrue(check(self.dest))

    def test_migration_and_rollback(self):
        for phase in ("Not initialized", "Specification", "Design", "Code"):
            with self.subTest(phase=phase):
                src = self.fixture(phase)
                before = snapshot(src)
                dest = self.base / (phase + "-new")
                migrate(src, dest)
                self.assertEqual(check(dest), [])
                self.assertIn(f"**Phase**: {phase}\n", (dest / "PROJECT.md").read_text())
                if phase != "Not initialized":
                    self.assertIn(before["AGENTS.md"], (dest / "AGENTS.md").read_bytes())
                for name in before:
                    if name.startswith(("decisions/DEC-", ".claude/skills/local/", "1-spec/requirements/REQ-",
                                        "3-code/implementation-log/TASK-", "3-code/api/verification")) or name in (
                                            ".gitignore", "2-design/architecture.md", "4-deploy/infrastructure/README.md"):
                        self.assertEqual(before[name], (dest / name).read_bytes(), name)
                if phase == "Code":
                    for c in ("api", "web"):
                        self.assertEqual(before[f"3-code/{c}/CLAUDE.md"], (dest / f"3-code/{c}/COMPONENT.md").read_bytes())
                    self.assertIn("api/COMPONENT.md", (dest / "3-code/SDLC.code.md").read_text())
                after = snapshot(dest)
                self.assertIn("Already migrated", migrate(dest, self.base / "again"))
                self.assertEqual(snapshot(dest), after)
                shutil.rmtree(dest)
                self.assertEqual(snapshot(src), before)

    def test_collisions_leave_source_intact(self):
        src = self.fixture("Specification")
        (src / "PROJECT.md").write_text("User data")
        before = snapshot(src)
        with self.assertRaises(ValueError):
            migrate(src, self.dest)
        self.assertFalse(self.dest.exists())
        self.assertEqual(snapshot(src), before)

    def test_damage_reports_paths_without_mutation(self):
        migrate(self.fixture("Code"), self.dest)
        for name, old, new, error in [
            ("AGENTS.md", "](SDLC.md)", "](missing.md)", "broken link"),
            ("3-code/tasks.md", "TASK-save-web", "TASK-save-api", "duplicate task"),
            ("3-code/tasks.md", "| TASK-save-api | 2026", "| TASK-save-web | 2026", "cyclic dependency"),
            ("3-code/tasks.md", "| TASK-save-api | 2026", "| TASK-unknown | 2026", "unknown dependencies"),
            ("1-spec/SDLC.spec.md", "](goals/GOAL-save-books.md)", "removed", "index row"),
            ("PROJECT.md", "1/2 tasks", "2/2 tasks", "task counts"),
            (".agents/skills/sdlc-init/SKILL.md", "workflows/init.md", "workflows/fix.md", "wrong workflow"),
            ("3-code/api/COMPONENT.md", None, None, "component list"),
        ]:
            with self.subTest(name=name):
                path = self.dest / name
                original = path.read_text()
                if old:
                    path.write_text(original.replace(old, new))
                else:
                    path.unlink()
                before = snapshot(self.dest)
                self.assertIn(error, "\n".join(check(self.dest)))
                self.assertEqual(snapshot(self.dest), before)
                path.write_text(original)

    def test_shared_requirement_status_after_partial_execution(self):
        migrate(self.fixture("Code"), self.dest)
        req = self.dest / "1-spec/requirements/REQ-F-save-book.md"
        self.assertEqual(check(self.dest), [])
        req.write_text(req.read_text().replace("Status: Approved", "**Status**: Implemented (2026-01-04)"))
        self.assertIn("requirement status disagrees", "\n".join(check(self.dest)))

    def test_custom_rules_and_conflicts(self):
        src = self.fixture("Code")
        root = src / "CLAUDE.md"
        root.write_text(root.read_text() + "\n## Team conventions\nUse local dependencies.\n")
        root.chmod(0o600)
        migrate(src, self.dest)
        self.assertIn("Team conventions", (self.dest / "CLAUDE.md").read_text())
        self.assertEqual((self.dest / "PROJECT.md").stat().st_mode & 0o777, 0o600)
        root.write_text(root.read_text().replace("## Language Policy", "## Replaced policy"))
        with self.assertRaises(ValueError):
            migrate(src, self.base / "collision")
        self.assertFalse((self.base / "collision").exists())

    def test_unknown_version_and_nested_output(self):
        src = self.fixture("Design")
        with self.assertRaises(ValueError):
            migrate(src, src / "nested")
        (src / "FRAMEWORK.md").write_text("unknown version")
        with self.assertRaises(ValueError):
            migrate(src, self.dest)
        self.assertFalse(self.dest.exists())

"""Read-only preflight for maintainers."""
import subprocess
from pathlib import Path

FORK = "minhtet-ko/ai-sdlc-framework-multi-agent"


def check(root, urls):
    allowed = {prefix + FORK + end for prefix in ("https://github.com/", "git@github.com:")
               for end in ("", ".git")}
    if not urls or any(url not in allowed for url in urls):
        raise ValueError("Expected only the Multi-Agent Edition fork as origin")
    for marker in ("CHANGELOG.md", "RATIONALE.md", "tools/export.py",
                   ".claude/skills/SDLC-release/SKILL.md", "tests/check_framework.py"):
        if not (root / marker).is_file():
            raise ValueError(f"Missing maintainer file: {marker}")
    if (root / "README.md").read_text().splitlines()[0] != "# AI SDLC Framework":
        raise ValueError("Unexpected project title")
    if "**Phase**: Not initialized" not in (root / "PROJECT.md").read_text().splitlines():
        raise ValueError("Cannot release an initialized project")
    if FORK not in (root / "FRAMEWORK.md").read_text():
        raise ValueError("Wrong framework identity")


if __name__ == "__main__":
    urls = []
    for args in ([], ["--push"]):
        urls.extend(subprocess.check_output(
            ["git", "remote", "get-url", *args, "--all", "origin"], text=True).splitlines())
    check(Path.cwd(), urls)
    print("Fork identity and maintenance markers verified. No changes made.")

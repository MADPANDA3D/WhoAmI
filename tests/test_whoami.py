"""Exercise the public CLI in disposable workspaces."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "scripts" / "whoami.py"


class WorkspaceTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve() / "Sample work"
        self.base.mkdir()
        self.notes = self.base / ".whoami"

    def cli(self, action: str, *args: str, ok: bool = True) -> str:
        run = subprocess.run(
            [sys.executable, str(TOOL), action, str(self.base), *args],
            cwd=self.base,
            capture_output=True,
            check=False,
            text=True,
            timeout=10,
        )
        self.assertEqual(run.returncode, 0 if ok else 1, run.stderr)
        self.assertNotIn("Traceback", run.stderr)
        return run.stdout.strip() if ok else run.stderr.strip()

    def test_repeat_setup_preserves_edits(self) -> None:
        self.cli("init")
        self.assertIn(".whoami/PROJECTS.md", (self.base / "AGENTS.md").read_text())
        (self.notes / "HANDOVER.md").write_text("Keep my next step")
        self.assertNotIn("Created", self.cli("init"))
        self.cli("check")
        self.assertEqual((self.notes / "HANDOVER.md").read_text(), "Keep my next step")
        (self.notes / "BUGS.md").unlink()
        self.assertIn("BUGS.md", self.cli("check", ok=False))
        self.assertFalse((self.notes / "BUGS.md").exists())

    def test_existing_instructions(self) -> None:
        agent = self.base / "AGENTS.md"
        agent.write_text("Keep these rules\n")
        message = self.cli("init", ok=False)
        self.assertEqual(agent.read_text(), "Keep these rules\n")
        self.assertIn("Merge", message)
        agent.write_text(
            agent.read_text() + message[message.index("<!-- whoami -->") :]
        )
        self.cli("check")
        (self.base / "AGENTS.override.md").touch()
        self.assertIn("overriding", self.cli("check", ok=False))

    def test_preserves_fallback(self) -> None:
        (self.base / "CLAUDE.md").write_text("Review before changing")
        self.assertIn("CLAUDE.md", self.cli("init", ok=False))
        self.assertFalse((self.base / "AGENTS.md").exists())

    def test_nested_sibling_move_and_unregistered_checkout(self) -> None:
        (self.base / "orchard/api/src").mkdir(parents=True)
        (self.base / "orchard-old").mkdir()
        (self.base / "orchard/vendor/.git").mkdir(parents=True)
        self.cli("init", "orchard", "orchard/api")
        self.assertIn(
            "../../.whoami", (self.base / "orchard/api/AGENTS.md").read_text()
        )
        self.base = self.base.rename(self.base.with_name("Moved"))
        self.cli("check")
        self.assertEqual(
            self.cli("route", "orchard/api/src"), str(self.base / "orchard/api")
        )
        self.assertEqual(self.cli("route", "orchard"), str(self.base / "orchard"))
        for path in ["orchard-old", "orchard/vendor", ".", ".."]:
            self.cli("route", path, ok=False)

    def test_selective_lookup(self) -> None:
        (self.base / "orchard").mkdir()
        self.cli("init", ".", "orchard")
        (self.notes / "BUGS.md").write_text("Export in parent")
        local = self.base / "orchard/.whoami"
        (local / "MEMORY.md").write_text("# Decisions\n## Export CSV\nprivate content")
        found = self.cli("context", "orchard", "export")
        self.assertIn(str(local / "MEMORY.md") + ":2", found)
        self.assertIn("HANDOVER.md", found)
        self.assertIn("STANDARDS.md", found)
        self.assertNotIn("BUGS.md", found)
        self.assertNotIn("private content", found)
        self.cli("context", "orchard", " ", ok=False)

    def test_invalid_roots_do_not_write(self) -> None:
        for paths in [[".", "."], ["missing"], [".."], ["/"], ["a/../b"], ["C:/"]]:
            self.cli("init", *paths, ok=False)
        self.assertEqual(list(self.base.iterdir()), [])

    def test_registry_validation(self) -> None:
        self.cli("init")
        index = self.notes / "PROJECTS.md"
        for line in ["", "- `.`\n- `.`", "- `..`", "oops", "- `missing`"]:
            index.write_text(f"# Projects\n{line}\n")
            self.cli("route", ".", ok=False)

    def test_unmanaged_notes(self) -> None:
        self.notes.mkdir()
        (self.notes / "MEMORY.md").write_text("old")
        self.cli("init", ok=False)
        self.assertEqual(list(self.notes.iterdir()), [self.notes / "MEMORY.md"])

    def test_symlinks(self) -> None:
        alias = self.base / "link"
        try:
            alias.symlink_to(self.base.parent, target_is_directory=True)
        except OSError:
            self.skipTest("Directory links unavailable")
        self.cli("init", "link", ok=False)
        self.notes.symlink_to(alias, target_is_directory=True)
        self.cli("init", ok=False)
        self.assertFalse((self.base.parent / "PROJECTS.md").exists())
        self.notes.unlink()
        self.cli("init")
        (self.notes / "MEMORY.md").unlink()
        (self.notes / "MEMORY.md").symlink_to(self.notes / "BUGS.md")
        self.cli("context", ".", "export", ok=False)
        self.cli("check", ok=False)

    @unittest.skipUnless(shutil.which("git"), "Git unavailable")
    def test_private_notes_ignored(self) -> None:
        subprocess.run(["git", "init", "-q"], cwd=self.base, check=True)
        self.cli("init")
        subprocess.run(
            ["git", "check-ignore", "-q", ".whoami/HANDOVER.md"],
            cwd=self.base,
            check=True,
        )

    def test_ineffective_ignore(self) -> None:
        self.notes.mkdir()
        (self.notes / ".gitignore").write_text(" *\n")
        self.cli("init", ok=False)
        self.assertFalse((self.notes / "HANDOVER.md").exists())

    @unittest.skipUnless(shutil.which("git"), "Git unavailable")
    def test_tracked_notes(self) -> None:
        subprocess.run(["git", "init", "-q"], cwd=self.base, check=True)
        self.cli("init")
        subprocess.run(
            ["git", "add", "-f", ".whoami/HANDOVER.md"], cwd=self.base, check=True
        )
        self.assertIn("tracked", self.cli("check", ok=False))
        self.cli("init", ok=False)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "Named pipes unavailable")
    def test_special_file(self) -> None:
        self.notes.mkdir()
        os.mkfifo(self.notes / "PROJECTS.md")
        self.cli("init", ok=False)

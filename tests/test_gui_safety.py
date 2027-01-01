"""Headless GUI action tests: real file operations, stubbed user choices/Git."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import repo_manager_gui as gui
from licenses import write_license


class GuiSafety(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.project = Path(self.tmp.name) / "project"
        self.project.mkdir()
        self.app = gui.App.__new__(gui.App)
        self.app.cfg = dict(gui.CONFIG_DEFAULTS)
        self.app.cfg["KAYITLI_GIT_NAME"] = "Fixture"
        self.app.dry_run = False
        self.app.log = lambda *a, **k: None
        self.app.choice = lambda *a, **k: 0
        self.app.yesno = lambda *a, **k: True
        self.app.ask = lambda *a, **k: "Fixture"
        self.app.capture = lambda args, cwd=None: (
            (1, "") if args[:3] == ["gh", "repo", "view"] else (0, ""))
        self.proc = patch.object(gui.subprocess, "Popen", side_effect=AssertionError("unexpected command"))
        self.proc.start()
        self.addCleanup(self.proc.stop)

    def snapshot(self):
        return {str(p.relative_to(self.project)): p.read_bytes() if p.is_file() else None
                for p in self.project.rglob("*")}

    def test_new_dry_run_no_license_readme_or_ignore(self):
        (self.project / ".env").write_text("SYNTHETIC=1")
        (self.project / "node_modules").mkdir()
        self.app.dry_run = True
        initial = self.snapshot()
        self.app.t_new(str(self.project), "demo", "", True, "", True, "test", "MIT")
        self.assertEqual(initial, self.snapshot())

    def test_new_cancel_no_writes(self):
        (self.project / ".env").write_text("SYNTHETIC=1")
        self.app.confirm_summary = lambda *a: (_ for _ in ()).throw(gui.Abort("decline"))
        initial = self.snapshot()
        with self.assertRaises(gui.Abort):
            self.app.t_new(str(self.project), "demo", "", True, "", True, "test", "MIT")
        self.assertEqual(initial, self.snapshot())

    def test_existing_license_not_overwritten_even_explicit_choice(self):
        for name in ("LICENSE", "LICENCE.txt"):
            with self.subTest(name=name):
                target = self.project / name
                target.write_text("sentinel")
                self.assertIsNone(write_license(self.project, "MIT", "Fixture"))
                self.assertEqual(target.read_text(), "sentinel")
                self.assertEqual(list(self.project.iterdir()), [target])
                target.unlink()

    def test_update_cancel_protected_copy(self):
        source = self.project / "fixture.txt"
        source.write_text("source")
        wd = self.project / "demo"
        wd.mkdir()
        (wd / "fixture.txt").write_text("sentinel")
        before = self.snapshot()
        self.app.confirm_summary = lambda *a: (_ for _ in ()).throw(gui.Abort("decline"))
        self.app.capture = lambda args, cwd=None: (0, json.dumps({"defaultBranchRef": {"name": "main"}})) if args[:3] == ["gh", "repo", "view"] else (0, "")
        with patch.object(gui, "dangerous", side_effect=lambda p: Path(p) == self.project):
            with self.assertRaises(gui.Abort):
                self.app.t_update("owner/demo", str(source), "test")
        self.assertEqual(before, self.snapshot())


    def test_update_dry_run_missing_protected_destination(self):
        source = self.project / "fixture.txt"
        source.write_text("source")
        before = self.snapshot()
        self.app.dry_run = True
        self.app.capture = lambda args, cwd=None: (0, json.dumps({"defaultBranchRef": {"name": "main"}})) if args[:3] == ["gh", "repo", "view"] else (0, "")
        with patch.object(gui, "dangerous", side_effect=lambda p: Path(p) == self.project):
            self.app.t_update("owner/demo", str(source), "test")
        self.assertEqual(before, self.snapshot())

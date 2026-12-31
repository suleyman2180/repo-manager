"""Installer startup preflight checks, with no host installation or login."""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import kurulum


class InstallerTests(unittest.TestCase):
    def test_missing_required_dependency_prevents_false_success(self):
        with patch.object(kurulum, "OS", "Windows"), \
             patch.object(kurulum.sys, "argv", ["kurulum.py"]), \
             patch.object(kurulum, "check_deps", return_value=["tk"]), \
             patch.object(kurulum, "ask_settings") as settings, \
             patch.object(kurulum, "desktop_dir") as desktop, \
             patch.object(kurulum, "windows_shortcuts") as shortcuts, \
             patch.object(kurulum, "ask_star_and_open") as star, \
             contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(kurulum.kurulum(), 1)
            settings.assert_not_called()
            desktop.assert_not_called()
            shortcuts.assert_not_called()
            star.assert_not_called()

    def test_windows_desktop_is_valid_utf8_and_created(self):
        import base64
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "Türkçe masaüstü"
            encoded = base64.b64encode(str(target).encode("utf-8")).decode("ascii")
            with patch.object(kurulum, "OS", "Windows"), \
                 patch.object(kurulum, "out_of", return_value=(0, encoded)):
                self.assertEqual(kurulum.desktop_dir(), target)
                self.assertTrue(target.is_dir())

    def test_windows_fallback_desktop_created(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch.object(kurulum, "OS", "Windows"), \
                 patch.object(kurulum.Path, "home", return_value=Path(temp)), \
                 patch.object(kurulum, "out_of", return_value=(1, "")):
                desktop = kurulum.desktop_dir()
                self.assertEqual(desktop, Path(temp) / "Desktop")
                self.assertTrue(desktop.is_dir())

    def test_incomplete_project_prevents_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            gui = base / "repo_manager_gui.py"
            gui.write_text("# incomplete fixture", encoding="utf-8")
            with patch.object(kurulum, "OS", "Windows"), \
                 patch.object(kurulum, "BASE", base), \
                 patch.object(kurulum, "GUI", gui), \
                 patch.object(kurulum.sys, "argv", ["kurulum.py"]), \
                 patch.object(kurulum, "check_deps", return_value=[]) as deps, \
                 patch.object(kurulum, "ask_settings") as settings, \
                 patch.object(kurulum, "desktop_dir"), \
                 patch.object(kurulum, "windows_shortcuts"), \
                 patch.object(kurulum, "ask_star_and_open"), \
                 contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(kurulum.kurulum(), 1)
                deps.assert_not_called()
                settings.assert_not_called()

    def test_windows_shortcut_targets_diagnostic_launcher(self):
        import base64
        with tempfile.TemporaryDirectory() as tmp:
            desk = Path(tmp)
            shortcut = desk / "GitHub Manager.lnk"
            commands = []
            def fake_run(args, **kwargs):
                commands.append(args)
                shortcut.touch()
            with patch.object(kurulum, "run", side_effect=fake_run), \
                 contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(kurulum.windows_shortcuts(desk), [shortcut])
            script = base64.b64decode(commands[0][-1]).decode("utf-16-le")
            self.assertIn("launcher.py", script)
            self.assertNotIn("-ExecutionPolicy", commands[0])

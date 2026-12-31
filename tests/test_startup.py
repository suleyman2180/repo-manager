"""Regression tests for startup failures before a Tk window exists."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class StartupTests(unittest.TestCase):
    def test_incomplete_checkout_has_actionable_error_not_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            # Simulate a user who downloaded GUI only, not the full source tree.
            shutil.copy(ROOT / "repo_manager_gui.py", target)
            if (ROOT / "launcher.py").exists():
                shutil.copy(ROOT / "launcher.py", target)
            result = subprocess.run(
                [sys.executable, str(target / "repo_manager_gui.py")],
                cwd=target, capture_output=True, text=True, encoding="utf-8",
                errors="replace", timeout=10,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Repo Manager", result.stderr)
            self.assertIn("licenses", result.stderr)
            self.assertNotIn("Traceback (most recent call last)", result.stderr)

    def test_pythonw_missing_console_uses_native_error_dialog(self):
        import ctypes
        from unittest.mock import Mock, patch
        import launcher
        windll = Mock()
        with patch.object(launcher.sys, "stderr", None), \
             patch.object(launcher.os, "name", "nt"), \
             patch.object(ctypes, "windll", windll, create=True):
            launcher.report_error("sentetik başlangıç hatası")
        windll.user32.MessageBoxW.assert_called_once_with(
            None, "sentetik başlangıç hatası", "Repo Manager", 0x10)

    def test_successful_startup_returns_zero(self):
        from unittest.mock import Mock, patch
        import launcher
        gui = Mock()
        with patch.object(launcher.importlib, "import_module", return_value=gui):
            self.assertEqual(launcher.main(), 0)
        gui.App.return_value.mainloop.assert_called_once()

    def test_app_constructor_failure_returns_nonzero(self):
        import contextlib
        import io
        from unittest.mock import Mock, patch
        import launcher
        gui = Mock()
        gui.App.side_effect = RuntimeError("synthetic Tk failure")
        with patch.object(launcher.importlib, "import_module", return_value=gui), \
             contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(launcher.main(), 1)
        self.assertIn("synthetic Tk failure", err.getvalue())

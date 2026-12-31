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

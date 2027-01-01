"""Native Windows entry point and shortcut checks; no real GitHub calls."""
import base64
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

import kurulum
import launcher
import repo_manager_gui as gui


@unittest.skipUnless(os.name == "nt", "requires native Windows with Tk")
class WindowsSmoke(unittest.TestCase):
    def test_real_tk_window_opens_via_launcher(self):
        observed = []

        def start_fixture(app):
            app.base_status = "Sentetik başlangıç"

        def inspect_and_close(app):
            try:
                deadline = time.monotonic() + 5
                while app.busy and time.monotonic() < deadline:
                    app.root.update()
                    time.sleep(0.02)
                app.root.update_idletasks()
                self.assertFalse(app.busy)
                observed.append((app.root.title(), len(app.nb.tabs())))
                self.assertTrue(app.root.winfo_exists())
            finally:
                app.root.destroy()

        with patch.object(gui.App, "t_startup", start_fixture), \
             patch.object(gui.App, "mainloop", inspect_and_close), \
             patch.object(gui.App, "capture", side_effect=AssertionError("no real gh/git")), \
             patch.object(gui.App, "run", side_effect=AssertionError("no real gh/git")), \
             patch.object(gui, "load_config", return_value=dict(gui.CONFIG_DEFAULTS)):
            self.assertEqual(launcher.main(), 0)
        self.assertEqual(observed, [("GitHub Yönetim Paneli", 7)])

    def test_real_shortcut_in_unicode_path(self):
        with tempfile.TemporaryDirectory() as temp:
            desk = Path(temp) / "Türkçe masaüstü"
            desk.mkdir()
            created = kurulum.windows_shortcuts(desk)
            self.assertEqual(created, [desk / "GitHub Manager.lnk"])
            # Inspect the actual COM shortcut instead of executing it.
            quoted = "'" + str(created[0]).replace("'", "''") + "'"
            script = (
                "$s=(New-Object -COM WScript.Shell).CreateShortcut(" + quoted + "); "
                "$j=@{target=$s.TargetPath; arguments=$s.Arguments; cwd=$s.WorkingDirectory}"
                " | ConvertTo-Json -Compress; "
                "[Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($j))"
            )
            command = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
            result = subprocess.run(
                ["powershell", "-NoProfile", "-NonInteractive", "-EncodedCommand", command],
                capture_output=True, text=True, check=True, timeout=20,
            )
            actual = json.loads(base64.b64decode(result.stdout.strip()).decode("utf-8"))
            pyw = Path(sys.executable).with_name("pythonw.exe")
            expected = pyw if pyw.exists() else Path(sys.executable)
            self.assertEqual(os.path.normcase(actual["target"]), os.path.normcase(str(expected)))
            self.assertEqual(actual["arguments"], '"' + str(kurulum.BASE / "launcher.py") + '"')
            self.assertEqual(os.path.normcase(actual["cwd"]), os.path.normcase(str(kurulum.BASE)))

    def test_cmd_launcher_from_another_directory(self):
        import shutil
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            project = root / "Türkçe proje"
            project.mkdir()
            script = project / "baslat.cmd"
            shutil.copy(kurulum.BASE / "baslat.cmd", script)
            (project / "launcher.py").write_text(
                "from pathlib import Path\nprint('FIXTURE_LAUNCHED')\n"
                "assert Path.cwd().samefile(Path(__file__).resolve().parent)\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                ["cmd.exe", "/d", "/c", "call", str(script)],
                cwd=root, capture_output=True, text=True, encoding="utf-8",
                errors="replace", input="\n", timeout=20,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("FIXTURE_LAUNCHED", result.stdout)
            # A failed child must leave visible guidance and preserve its code.
            (project / "launcher.py").write_text("raise SystemExit(7)\n", encoding="utf-8")
            failed = subprocess.run(
                ["cmd.exe", "/d", "/c", "call", str(script)],
                cwd=root, capture_output=True, text=True, encoding="utf-8",
                errors="replace", input="\n", timeout=20,
            )
            self.assertEqual(failed.returncode, 7, failed.stdout + failed.stderr)
            self.assertIn("baslatilamadi", failed.stdout)

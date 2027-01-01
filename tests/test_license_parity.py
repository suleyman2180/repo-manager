import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from licenses import get_license_text, write_license

ROOT = Path(__file__).resolve().parents[1]


class LicenseParity(unittest.TestCase):
    def test_full_apache_and_gpl_terms(self):
        apache = get_license_text("Apache-2.0", "Fixture")
        gpl = get_license_text("GPL-3.0", "Fixture")
        self.assertIn("9. Accepting Warranty or Additional Liability", apache)
        self.assertIn("END OF TERMS AND CONDITIONS", apache)
        self.assertIn("17. Interpretation of Sections 15 and 16", gpl)
        self.assertIn("END OF TERMS AND CONDITIONS", gpl)
        self.assertIn("Free Software Foundation, Inc.", gpl)

    def test_cli_generator_matches_gui_for_each_license(self):
        with tempfile.TemporaryDirectory() as temp:
            for kind in ("MIT", "Apache-2.0", "GPL-3.0"):
                with self.subTest(kind=kind):
                    shell_dir = Path(temp) / (kind + "-shell")
                    gui_dir = Path(temp) / (kind + "-gui")
                    shell_dir.mkdir()
                    gui_dir.mkdir()
                    result = subprocess.run([sys.executable, str(ROOT / "licenses.py"),
                                             str(shell_dir), kind, "Fixture"], capture_output=True,
                                            env={**os.environ, "PYTHONIOENCODING": "cp1252"})
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn("LICENSE", result.stdout.decode("utf-8"))
                    actual = write_license(gui_dir, kind, "Fixture")
                    self.assertTrue((shell_dir / "LICENSE").is_file())
                    self.assertEqual((shell_dir / "LICENSE").read_bytes(), actual.read_bytes())

"""Entry-point tests: fake Git/GitHub CLI, disposable HOME and repository."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "repo-manager.sh"


class TestDryRun(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.project = self.root / "project"
        self.project.mkdir()
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.log = self.root / "calls"
        for name, body in {
            "git": '''#!/bin/bash
printf 'git %s\n' "$*" >> "$CALL_LOG"
case "$*" in
  "config user.name"|"config user.email") exit 1;;
  "diff --cached --quiet") exit 1;;
  "rev-parse --show-toplevel") exit 1;;
  "remote get-url origin") exit 1;;
esac
exit 0
''',
            "gh": '''#!/bin/bash
printf 'gh %s\n' "$*" >> "$CALL_LOG"
case "$*" in
  "repo list"*) echo "owner/demo";;
  *defaultBranchRef*) echo main;;
  *isPrivate*) echo false;;
  *" --json url"*) echo https://example.invalid/owner/demo.git;;
esac
exit 0
''',
        }.items():
            p = self.bin / name
            p.write_text(body)
            p.chmod(0o755)
        self.env = {"HOME": str(self.home), "PATH": f"{self.bin}:/usr/bin:/bin",
                    "CALL_LOG": str(self.log), "LANG": "C.UTF-8"}

    def snapshot(self):
        return {str(p.relative_to(self.root)): (p.read_bytes() if p.is_file() else None)
                for base in (self.home, self.project) for p in base.rglob("*")}

    def run_cli(self, args, answers=""):
        return subprocess.run(["bash", str(SCRIPT), *args], cwd=self.project,
                              env=self.env, input=answers, text=True,
                              capture_output=True, timeout=10)

    def assert_no_mutation(self, before, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(before, self.snapshot(), result.stdout + result.stderr)
        calls = self.log.read_text() if self.log.exists() else ""
        for command in ("git init", "git branch -M", "git add", "git commit",
                        "git push", "git fetch", "git config --", "git remote add",
                        "git remote set-url", "gh auth setup-git", "gh repo create"):
            self.assertNotIn(command, calls)

    def test_dry_run_short_does_not_write_ignore_or_identity(self):
        (self.project / "node_modules").mkdir()
        (self.project / ".env").write_text("SYNTHETIC=1")
        before = self.snapshot()
        result = self.run_cli(["-n", "-r", "owner/demo", "-d", str(self.project), "-y"],
                              "1\nSynthetic User\nsynthetic@example.invalid\n")
        self.assertIn("DRY-RUN", result.stdout)
        self.assert_no_mutation(before, result)

    def test_long_flag_is_real_dry_run(self):
        before = self.snapshot()
        result = self.run_cli(["--dry-run", "-r", "owner/demo", "-d", str(self.project), "-y"],
                              "Synthetic User\nsynthetic@example.invalid\n")
        self.assertIn("DRY-RUN", result.stdout)
        self.assert_no_mutation(before, result)

    def protected_file(self, existing=False):
        downloads = self.home / "Downloads"
        downloads.mkdir()
        source = downloads / "sample.txt"
        source.write_text("source")
        if existing:
            dest = downloads / "demo"
            dest.mkdir()
            (dest / "sample.txt").write_text("SENTINEL")
        return source

    def test_protected_file_dry_run_missing_destination(self):
        source = self.protected_file()
        before = self.snapshot()
        result = self.run_cli(["-n", "-r", "owner/demo", "-d", str(source), "-y"],
                              "Synthetic User\nsynthetic@example.invalid\n")
        self.assertIn("DRY-RUN", result.stdout)
        self.assertNotIn("Dizine geçilemedi", result.stdout + result.stderr)
        self.assert_no_mutation(before, result)

    def test_protected_file_decline_preserves_destination(self):
        source = self.protected_file(existing=True)
        before = self.snapshot()
        result = self.run_cli(["-r", "owner/demo", "-d", str(source)], "h\n")
        self.assert_no_mutation(before, result)

    def test_protected_file_decline_missing_destination(self):
        source = self.protected_file()
        before = self.snapshot()
        result = self.run_cli(["-r", "owner/demo", "-d", str(source)], "h\n")
        self.assert_no_mutation(before, result)

    def test_decline_does_not_write_planned_ignore(self):
        (self.project / ".env").write_text("SYNTHETIC=1")
        (self.project / "node_modules").mkdir()
        before = self.snapshot()
        result = self.run_cli(["-r", "owner/demo", "-d", str(self.project)], "1\ne\nh\n")
        self.assert_no_mutation(before, result)

    def test_interactive_protected_file_dry_run(self):
        source = self.protected_file(existing=True)
        before = self.snapshot()
        result = self.run_cli(["-n"], f"2\n1\n2\n{source}\nh\n0\n")
        self.assert_no_mutation(before, result)


if __name__ == "__main__":
    unittest.main()

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MAIN_PY = REPO_ROOT / "src" / "main.py"


class TestFileIntegrityMonitor(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.work_dir = Path(self.temp_dir.name)
        self.target_dir = self.work_dir / "monitored"
        self.target_dir.mkdir()
        self.baseline = self.work_dir / "baseline.json"

        (self.target_dir / "a.txt").write_text("alpha", encoding="utf-8")
        (self.target_dir / "b.txt").write_text("beta", encoding="utf-8")

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(MAIN_PY), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_init_and_clean_verify(self) -> None:
        init_res = self.run_cli("init", "--dir", str(self.target_dir), "--baseline", str(self.baseline))
        self.assertEqual(init_res.returncode, 0, init_res.stderr)
        self.assertTrue(self.baseline.exists())

        verify_res = self.run_cli(
            "verify", "--dir", str(self.target_dir), "--baseline", str(self.baseline), "--json"
        )
        self.assertEqual(verify_res.returncode, 0, verify_res.stderr)
        report = json.loads(verify_res.stdout)
        self.assertTrue(report["is_clean"])
        self.assertEqual(report["added"], [])
        self.assertEqual(report["modified"], [])
        self.assertEqual(report["deleted"], [])

    def test_detects_added_modified_deleted(self) -> None:
        self.run_cli("init", "--dir", str(self.target_dir), "--baseline", str(self.baseline))

        (self.target_dir / "a.txt").write_text("tampered", encoding="utf-8")
        (self.target_dir / "b.txt").unlink()
        (self.target_dir / "c.txt").write_text("new file", encoding="utf-8")

        verify_res = self.run_cli(
            "verify", "--dir", str(self.target_dir), "--baseline", str(self.baseline), "--json"
        )
        self.assertEqual(verify_res.returncode, 0, verify_res.stderr)
        report = json.loads(verify_res.stdout)
        self.assertFalse(report["is_clean"])
        self.assertEqual(report["modified"], ["a.txt"])
        self.assertEqual(report["deleted"], ["b.txt"])
        self.assertEqual(report["added"], ["c.txt"])


if __name__ == "__main__":
    unittest.main()

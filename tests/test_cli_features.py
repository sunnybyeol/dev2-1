"""CLI 편의 기능을 임시 폴더에서 확인한다."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class CliFeatureTests(unittest.TestCase):
    def test_retry_limit_budget_and_log(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            def run(*args, input_text=None):
                return subprocess.run(
                    [sys.executable, "-m", "budget_app", "-data-dir", str(root), *args],
                    input=input_text, text=True, encoding="utf-8", capture_output=True,
                    env={**os.environ, "PYTHONUTF8": "1"})
            added = run("add", input_text="잘못된날짜\n2026-12-01\nexpense\n없는분류\nfood\n0\n1000\n점심\nmeal\n")
            self.assertEqual(added.returncode, 0, added.stderr)
            self.assertIn("[오류]", added.stdout)
            search = run("search", "-limit", "1", "-time")
            self.assertEqual(search.returncode, 0, search.stderr)
            self.assertIn("[실행 시간]", search.stderr)
            self.assertEqual(run("search", "-limit", "0").returncode, 2)
            self.assertEqual(run("budget", "set", "-month", "2026-12", "-amount", "5000").returncode, 0)
            self.assertIn("2026-12 | 5,000원", run("budget", "list").stdout)
            log = (root / "app.log").read_text(encoding="utf-8")
            self.assertIn("command=search exit=0", log)
            self.assertNotIn("점심", log)


if __name__ == "__main__":
    unittest.main()

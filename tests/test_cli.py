"""CLI를 별도 프로세스로 실행해 파일 저장 흐름을 확인한다."""
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


class CliTests(unittest.TestCase):
    def test_commands(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            data = root / "data"

            # 실제 명령의 출력과 종료 코드를 함께 확인한다.
            def run(*args, input_text=None, expected=0):
                result = subprocess.run(
                    [sys.executable, "-m", "budget_app", "-data-dir", str(data), *args],
                    input=input_text, text=True, encoding="utf-8", capture_output=True,
                    env={**os.environ, "PYTHONUTF8": "1"}, check=False,
                )
                self.assertEqual(result.returncode, expected, result.stderr)
                self.assertNotIn("Traceback", result.stderr)
                return result.stdout + result.stderr

            self.assertIn("usage:", run("-help"))
            run("category", "add", "-name", "coffee")
            output = run("add", input_text="2026-12-15\nexpense\ncoffee\n5000\n라테\nmeal\n")
            transaction_id = re.search(r"TX-[0-9a-f]{32}", output).group()
            self.assertIn(transaction_id, run("list", "-limit", "1"))
            self.assertIn(transaction_id, run("search", "-tag", "meal", "-type", "expense"))
            run("update", "-id", transaction_id, "-amount", "6000")
            run("budget", "set", "-month", "2026-12", "-amount", "5000")
            self.assertIn("6,000", run("summary", "-month", "2026-12"))
            run("category", "remove", "-name", "coffee", expected=1)
            output = root / "export.csv"
            run("export", "-out", str(output), "-month", "2026-12")
            self.assertTrue(output.is_file())
            run("import", "-from", str(output))
            run("recurring", "add", "-type", "expense", "-category", "rent",
                "-amount", "10000", "-day", "31", "-start", "2026-01")
            run("recurring", "generate", "-month", "2026-02")
            self.assertIn("2026-02-28", run("list"))
            run("recurring", "generate", "-month", "2026-02")
            run("backup")
            self.assertEqual(len(list((data / "backups").glob("*.zip"))), 1)
            run("delete", "-id", transaction_id)
            run("delete", "-id", transaction_id, expected=1)


if __name__ == "__main__":
    unittest.main()

"""CSV 저장 시점과 오류 종료 코드를 확인한다."""
import csv
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from budget_app.exchange import import_csv
from budget_app.service import BudgetService
from budget_app.storage import DataStore


class ImportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.store = DataStore(self.root / "data")
        self.service = BudgetService(self.store)
        self.service.create("2026-12-01", "income", "salary", 10000)

    def test_invalid_rows_are_reported_and_valid_rows_saved(self):
        path = self.root / "input.csv"
        path.write_text("date,type,category,amount,memo,tags\n"
                        "2026-12-02,expense,food,500,간식,meal\n"
                        "2026-12-03,expense,food,0,,\n"
                        "2026-12-04,expense,food,1000,,,extra\n", encoding="utf-8")
        imported, skipped, messages = import_csv(self.service, path)
        self.assertEqual((imported, skipped), (1, 2))
        self.assertEqual(len(messages), 2)
        self.assertEqual(len(list(self.store.transactions.iter_transactions())), 2)

    def test_broken_csv_leaves_existing_file_unchanged(self):
        path = self.root / "broken.csv"
        path.write_text('date,type,category,amount,memo,tags\n'
                        '2026-12-02,expense,food,500,간식,meal\n'
                        '2026-12-03,expense,food,1000,"닫히지 않음', encoding="utf-8")
        before = (self.store.directory / "transactions.jsonl").read_bytes()
        with self.assertRaises(csv.Error):
            import_csv(self.service, path)
        self.assertEqual(before, (self.store.directory / "transactions.jsonl").read_bytes())

    def test_duplicate_or_unknown_header_is_rejected(self):
        path = self.root / "header.csv"
        for header in ("date,type,category,amount,amount", "date,type,category,amount,other"):
            path.write_text(header + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                import_csv(self.service, path)

    def test_failed_replace_keeps_original(self):
        path = self.root / "input.csv"
        path.write_text("date,type,category,amount\n2026-12-02,expense,food,500\n", encoding="utf-8")
        original = self.store.directory / "transactions.jsonl"
        before = original.read_bytes()
        with patch("budget_app.storage.os.replace", side_effect=OSError("쓰기 실패")):
            with self.assertRaises(OSError):
                import_csv(self.service, path)
        self.assertEqual(original.read_bytes(), before)
    def test_exit_codes(self):
        def run(*args, input_text=None):
            return subprocess.run([sys.executable, "-m", "budget_app", "-data-dir",
                                   str(self.store.directory), *args], input=input_text,
                                  text=True, encoding="utf-8", capture_output=True,
                                  env={**os.environ, "PYTHONUTF8": "1"})
        self.assertEqual(run("list").returncode, 0)
        self.assertEqual(run("list", "-limit", "0").returncode, 2)
        self.assertEqual(run("import", "-from", str(self.root / "missing.csv")).returncode, 3)
        self.assertEqual(run("add", input_text="").returncode, 130)


if __name__ == "__main__":
    unittest.main()

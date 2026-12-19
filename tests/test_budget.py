"""임시 폴더에서 거래와 반복 규칙을 확인한다."""
from pathlib import Path
import tempfile
import unittest

from budget_app.exchange import export_csv, import_csv
from budget_app.models import AppError
from budget_app.service import BudgetService
from budget_app.storage import DataStore


class BudgetTests(unittest.TestCase):
    def setUp(self):
        # 실제 저장 폴더에 영향을 주지 않도록 임시 폴더를 사용한다.
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.store = DataStore(self.root / "data")
        self.service = BudgetService(self.store)

    def tearDown(self):
        self.temp.cleanup()

    def test_transactions_and_summary(self):
        first = self.service.create("2026-12-01", "income", "salary", 100000)
        second = self.service.create("2026-12-12", "expense", "food", 15000, "점심", "meal")
        self.assertEqual([t.id for t in self.service.search()], [second.id, first.id])
        self.service.update(second.id, {"amount": "20000"})
        self.service.set_budget("2026-12", 10000)
        summary = self.service.summary("2026-12", 3)
        self.assertEqual((summary["income"], summary["expense"], summary["budget"]), (100000, 20000, 10000))
        with self.assertRaises(AppError):
            self.service.remove_category("food")
        self.store.transactions.delete(second.id)
        self.service.remove_category("food")
        with self.assertRaises(AppError):
            self.store.transactions.delete(second.id)

    def test_csv_and_recurring(self):
        source = self.root / "input.csv"
        source.write_text("date,type,category,amount,memo,tags\n2026-12-03,expense,food,500,간식,meal\n2026-12-04,expense,food,0,,\n", encoding="utf-8")
        imported, skipped, _ = import_csv(self.service, source)
        self.assertEqual((imported, skipped), (1, 1))
        self.service.add_recurring("expense", "rent", 1000, 31, "2026-01")
        self.assertEqual(self.service.generate_recurring("2026-02"), (1, 0))
        self.assertEqual(self.service.generate_recurring("2026-02"), (0, 1))
        output = self.root / "output.csv"
        self.assertEqual(export_csv(self.service.search(), output, self.store.directory), 2)
        self.assertTrue(self.store.backup().is_file())

    def test_invalid_input(self):
        for date, kind, category, amount in (
            ("2026-13-40", "expense", "food", 1),
            ("2026-12-01", "other", "food", 1),
            ("2026-12-01", "expense", "missing", 1),
            ("2026-12-01", "expense", "food", 0),
        ):
            with self.assertRaises(AppError):
                self.service.create(date, kind, category, amount)


if __name__ == "__main__":
    unittest.main()

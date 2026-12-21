"""JSONL 저장소. 거래는 날짜와 ID 내림차순으로 저장한다."""
from dataclasses import asdict
from datetime import datetime
import heapq
import json
import os
from pathlib import Path
import tempfile
from typing import Iterable, Iterator
from uuid import uuid4
from zipfile import ZipFile, ZIP_DEFLATED

from .models import AppError, Transaction

DEFAULT_CATEGORIES = ("food", "transport", "rent", "salary", "etc")


# 임시 파일을 완성한 뒤 교체해 기존 데이터의 손상을 줄인다.
def atomic_write(path: Path, lines: Iterable[dict]) -> None:
    """같은 폴더의 임시 파일을 완성한 뒤 교체해 중간 상태를 남기지 않는다."""
    temporary = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="\n",
                                         dir=path.parent, delete=False) as output:
            temporary = Path(output.name)
            for row in lines:
                output.write(json.dumps(row, ensure_ascii=False) + "\n")
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


class JsonLines:
    def __init__(self, path: Path):
        self.path = path

    def rows(self) -> Iterator[dict]:
        with self.path.open(encoding="utf-8") as source:
            for number, line in enumerate(source, 1):
                if not line.strip():
                    continue
                try:
                    row = json.loads(line)
                    if not isinstance(row, dict):
                        raise ValueError
                except ValueError:
                    raise OSError(f"{self.path.name} {number}번째 줄을 읽을 수 없습니다. 백업 파일을 확인하세요.") from None
                yield row

    def replace(self, rows: Iterable[dict]) -> None:
        atomic_write(self.path, rows)


class TransactionRepository:
    def __init__(self, path: Path):
        self.file = JsonLines(path)

    def iter_transactions(self) -> Iterator[Transaction]:
        # 파일 자체가 최신순이므로 한 줄씩 읽어도 출력 순서가 유지된다.
        for row in self.file.rows():
            try:
                item = Transaction.from_record(row)
            except (TypeError, KeyError, ValueError) as error:
                raise OSError("거래 저장 형식이 올바르지 않습니다. 백업을 확인하세요.") from error
            yield item

    def find(self, transaction_id: str) -> Transaction:
        for transaction in self.iter_transactions():
            if transaction.id == transaction_id:
                return transaction
        raise AppError(f"거래 ID {transaction_id}가 없습니다. list로 ID를 확인하세요.")

    def save(self, transaction: Transaction, replacing: str | None = None) -> None:
        # 수정할 거래를 제외하고 최신순을 유지하며 새 값을 합친다.
        existing = (item for item in self.iter_transactions() if item.id != replacing)
        ordered = heapq.merge(existing, (transaction,), key=lambda item: item.order_key, reverse=True)
        self.file.replace(asdict(item) for item in ordered)

    def add_many(self, transactions: Iterable[Transaction]) -> None:
        # 가져온 거래만 정렬하고 기존 거래와 합쳐 파일을 한 번 교체한다.
        additions = sorted(transactions, key=lambda item: item.order_key, reverse=True)
        if not additions:
            return
        ordered = heapq.merge(self.iter_transactions(), additions,
                              key=lambda item: item.order_key, reverse=True)
        self.file.replace(asdict(item) for item in ordered)

    def delete(self, transaction_id: str) -> None:
        self.find(transaction_id)
        self.file.replace(asdict(item) for item in self.iter_transactions() if item.id != transaction_id)


class DataStore:
    def __init__(self, directory: Path):
        self.directory = directory
        directory.mkdir(parents=True, exist_ok=True)
        # 거래, 카테고리, 예산, 반복 규칙을 각각 다른 파일에 저장한다.
        initial = {
            "transactions.jsonl": (),
            "categories.jsonl": ({"name": name} for name in DEFAULT_CATEGORIES),
            "budgets.jsonl": (),
            "recurring.jsonl": (),
        }
        # 기존 파일은 유지하고 없는 파일만 초기화한다.
        for name, rows in initial.items():
            path = directory / name
            if not path.exists():
                atomic_write(path, rows)
        self.transactions = TransactionRepository(directory / "transactions.jsonl")
        self.categories = JsonLines(directory / "categories.jsonl")
        self.budgets = JsonLines(directory / "budgets.jsonl")
        self.recurring = JsonLines(directory / "recurring.jsonl")

    def backup(self) -> Path:
        folder = self.directory / "backups"
        folder.mkdir(exist_ok=True)
        name = datetime.now().strftime("%Y%m%d-%H%M%S-%f") + "-" + uuid4().hex[:8] + ".zip"
        destination = folder / name
        with ZipFile(destination, "x", ZIP_DEFLATED) as archive:
            for filename in ("transactions.jsonl", "categories.jsonl", "budgets.jsonl", "recurring.jsonl"):
                archive.write(self.directory / filename, filename)
        return destination

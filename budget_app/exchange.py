"""고정 CSV 스키마로 가져오기와 내보내기."""
import csv
import os
from pathlib import Path
import tempfile
from typing import Iterator

from .models import AppError, Transaction
from .service import BudgetService

COLUMNS = ("date", "type", "category", "amount", "memo", "tags")


def import_csv(service: BudgetService, path: Path) -> tuple[int, int, list[str]]:
    pending: list[Transaction] = []
    skipped = 0
    messages: list[str] = []
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        fields = reader.fieldnames or []
        required = set(COLUMNS[:4])
        if (not required.issubset(fields) or not set(fields).issubset(COLUMNS)
                or len(fields) != len(set(fields))):
            raise AppError("CSV 헤더는 date,type,category,amount와 선택 항목 memo,tags만 사용하세요. 중복은 허용되지 않습니다.")
        for row in reader:
            number = reader.line_num
            try:
                if None in row or any(value is None for value in row.values()):
                    raise AppError("행의 열 개수가 헤더와 다릅니다.")
                pending.append(service.prepare_transaction(
                    row.get("date") or "", row.get("type") or "",
                    row.get("category") or "", row.get("amount") or "",
                    row.get("memo") or "", row.get("tags") or ""))
            except AppError as error:
                skipped += 1
                messages.append(f"{number}행: {error}")
    # 파일 읽기나 CSV 구문 분석이 실패하면 이 지점에 도달하지 않아 기존 거래가 유지된다.
    service.store.transactions.add_many(pending)
    return len(pending), skipped, messages


def export_csv(items: Iterator[Transaction], path: Path, data_dir: Path) -> int:
    protected = { (data_dir / name).resolve() for name in
                  ("transactions.jsonl", "categories.jsonl", "budgets.jsonl", "recurring.jsonl") }
    if path.resolve() in protected:
        raise AppError("저장 데이터 파일을 CSV 출력 경로로 사용할 수 없습니다. 다른 경로를 지정하세요.")
    # 출력이 끝난 임시 파일을 교체해 불완전한 CSV를 남기지 않는다.
    temporary = None
    count = 0
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="", dir=path.parent,
                                         delete=False) as output:
            temporary = Path(output.name)
            writer = csv.DictWriter(output, fieldnames=COLUMNS)
            writer.writeheader()
            for item in items:
                writer.writerow({"date": item.date, "type": item.type, "category": item.category,
                                 "amount": item.amount, "memo": item.memo, "tags": ",".join(item.tags)})
                count += 1
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()
    return count

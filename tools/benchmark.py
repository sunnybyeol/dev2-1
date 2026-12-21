"""임시 데이터로 스트리밍 검색과 목록 적재의 시간 및 메모리를 비교한다."""
import argparse
from pathlib import Path
import tempfile
from time import perf_counter
import tracemalloc

from budget_app.service import BudgetService
from budget_app.storage import DataStore, atomic_write


def measure(label, operation):
    tracemalloc.start()
    start = perf_counter()
    count = operation()
    elapsed = perf_counter() - start
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"{label}: 결과 {count:,}건, {elapsed:.2f}초, 최대 {peak / 1024 / 1024:.2f} MiB")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-count", type=int, default=100000)
    count = parser.parse_args().count
    if count < 1:
        parser.error("count는 1 이상이어야 합니다.")
    with tempfile.TemporaryDirectory() as temporary:
        store = DataStore(Path(temporary))
        # 저장소가 요구하는 날짜와 ID 내림차순으로 테스트 거래를 만든다.
        atomic_write(store.directory / "transactions.jsonl", (
            {"id": f"TX-{i:032x}", "date": "2026-12-01", "type": "expense",
             "category": "food", "amount": 1000, "memo": "점심" if i % 1000 == 0 else "기타",
             "tags": [], "recurring_key": ""}
            for i in range(count, 0, -1)))
        service = BudgetService(store)
        measure("스트리밍 검색", lambda: sum(1 for _ in service.search(query="점심")))
        measure("전체 목록 적재 후 검색", lambda: sum(
            1 for item in list(store.transactions.iter_transactions()) if "점심" in item.memo))


if __name__ == "__main__":
    main()

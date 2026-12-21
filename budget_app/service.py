"""입력 검증과 용돈 기입장 업무 규칙."""
from calendar import monthrange
from dataclasses import asdict, replace
from datetime import date
from typing import Iterator
from uuid import uuid4

from .models import (AppError, Transaction, category_name, parse_tags, positive_amount,
                     transaction_type, valid_date, valid_month)
from .storage import DataStore


# CLI와 CSV가 같은 검증 및 저장 규칙을 사용하도록 묶는다.
class BudgetService:
    def __init__(self, store: DataStore):
        self.store = store

    def categories(self) -> list[str]:
        return sorted(row["name"] for row in self.store.categories.rows())

    def require_category(self, value: str) -> str:
        name = category_name(value)
        if name not in self.categories():
            raise AppError(f"등록되지 않은 카테고리입니다: {name}. category add로 먼저 등록하세요.")
        return name

    def add_category(self, value: str) -> str:
        name = category_name(value)
        names = self.categories()
        if name in names:
            raise AppError(f"이미 등록된 카테고리입니다: {name}")
        self.store.categories.replace({"name": item} for item in sorted([*names, name]))
        return name

    def remove_category(self, value: str) -> str:
        name = self.require_category(value)
        if any(item.category == name for item in self.store.transactions.iter_transactions()):
            raise AppError("거래에서 사용하는 카테고리는 삭제할 수 없습니다. 거래를 먼저 수정하세요.")
        if any(rule["category"] == name for rule in self.store.recurring.rows()):
            raise AppError("반복 내역에서 사용하는 카테고리는 삭제할 수 없습니다. 반복 규칙을 먼저 제거하세요.")
        self.store.categories.replace({"name": item} for item in self.categories() if item != name)
        return name

    def create(self, date_value: str, kind: str, category: str, amount: object,
               memo: str = "", tags: str = "", recurring_key: str = "") -> Transaction:
        item = self.prepare_transaction(date_value, kind, category, amount, memo, tags, recurring_key)
        self.store.transactions.save(item)
        return item

    def prepare_transaction(self, date_value: str, kind: str, category: str, amount: object,
                            memo: str = "", tags: str = "", recurring_key: str = "") -> Transaction:
        # 저장 전에 검증만 수행해 CSV 전체를 읽은 뒤 한 번에 저장할 수 있다.
        return Transaction("TX-" + uuid4().hex, transaction_type(kind), valid_date(date_value),
                           positive_amount(amount), self.require_category(category),
                           memo.strip(), parse_tags(tags), recurring_key)

    def update(self, transaction_id: str, changes: dict) -> Transaction:
        old = self.store.transactions.find(transaction_id)
        if not changes:
            raise AppError("수정할 항목을 하나 이상 지정하세요.")
        checked = {}
        for key, value in changes.items():
            if key == "date":
                checked[key] = valid_date(value)
            elif key == "type":
                checked[key] = transaction_type(value)
            elif key == "category":
                checked[key] = self.require_category(value)
            elif key == "amount":
                checked[key] = positive_amount(value)
            elif key == "tags":
                checked[key] = parse_tags(value)
            elif key == "memo":
                checked[key] = value.strip()
        item = replace(old, **checked)
        self.store.transactions.save(item, replacing=transaction_id)
        return item

    def search(self, start: str | None = None, end: str | None = None,
               category: str | None = None, kind: str | None = None,
               query: str | None = None, tag: str | None = None) -> Iterator[Transaction]:
        if start:
            valid_date(start)
        if end:
            valid_date(end)
        if start and end and start > end:
            raise AppError("시작 날짜는 종료 날짜보다 늦을 수 없습니다.")
        wanted_category = category_name(category) if category else None
        wanted_type = transaction_type(kind) if kind else None
        # 거래를 한 줄씩 읽어 조건에 맞는 항목만 반환한다.
        for item in self.store.transactions.iter_transactions():
            # 날짜 내림차순이므로 시작일보다 오래된 거래부터는 읽기를 멈춘다.
            if start and item.date < start:
                break
            if end and item.date > end:
                continue
            if wanted_category and item.category != wanted_category:
                continue
            if wanted_type and item.type != wanted_type:
                continue
            if query and query.casefold() not in item.memo.casefold():
                continue
            if tag and tag.casefold() not in (value.casefold() for value in item.tags):
                continue
            yield item

    def set_budget(self, month: str, amount: object) -> int:
        month, amount = valid_month(month), positive_amount(amount)
        rows = [row for row in self.store.budgets.rows() if row["month"] != month]
        rows.append({"month": month, "amount": amount})
        self.store.budgets.replace(sorted(rows, key=lambda row: row["month"], reverse=True))
        return amount

    def budgets(self) -> list[dict]:
        return list(self.store.budgets.rows())

    def summary(self, month: str, top: int) -> dict:
        month = valid_month(month)
        if top <= 0:
            raise AppError("TOP 개수는 1 이상이어야 합니다.")
        income = expense = count = 0
        categories: dict[str, int] = {}
        # 선택한 월의 거래를 읽어 수입과 지출을 합산한다.
        for item in self.store.transactions.iter_transactions():
            if not item.date.startswith(month + "-"):
                continue
            count += 1
            if item.type == "income":
                income += item.amount
            else:
                expense += item.amount
                categories[item.category] = categories.get(item.category, 0) + item.amount
        budget = next((row["amount"] for row in self.store.budgets.rows() if row["month"] == month), None)
        return {"count": count, "income": income, "expense": expense, "balance": income - expense,
                "top": sorted(categories.items(), key=lambda pair: (-pair[1], pair[0]))[:top],
                "budget": budget}

    def add_recurring(self, kind: str, category: str, amount: object, day: object,
                      start: str, memo: str = "", tags: str = "") -> dict:
        day_number = positive_amount(day)
        if day_number > 31:
            raise AppError("반복 날짜는 1~31이어야 합니다.")
        rule = {"id": "RC-" + uuid4().hex, "type": transaction_type(kind),
                "category": self.require_category(category), "amount": positive_amount(amount),
                "day": day_number, "start": valid_month(start), "memo": memo.strip(),
                "tags": ",".join(parse_tags(tags))}
        self.store.recurring.replace([*self.store.recurring.rows(), rule])
        return rule

    def remove_recurring(self, rule_id: str) -> None:
        rules = list(self.store.recurring.rows())
        if not any(rule["id"] == rule_id for rule in rules):
            raise AppError(f"반복 규칙 ID {rule_id}가 없습니다. recurring list를 확인하세요.")
        self.store.recurring.replace(rule for rule in rules if rule["id"] != rule_id)

    def generate_recurring(self, month: str) -> tuple[int, int]:
        month = valid_month(month)
        year, month_number = map(int, month.split("-"))
        last_day = monthrange(year, month_number)[1]
        existing = {item.recurring_key for item in self.store.transactions.iter_transactions()
                    if item.recurring_key.endswith(":" + month)}
        created = skipped = 0
        for rule in self.store.recurring.rows():
            if rule["start"] > month:
                continue
            key = rule["id"] + ":" + month
            if key in existing:
                skipped += 1
                continue
            day = min(rule["day"], last_day)
            self.create(f"{month}-{day:02d}", rule["type"], rule["category"], rule["amount"],
                        rule["memo"], rule["tags"], key)
            existing.add(key)
            created += 1
        return created, skipped

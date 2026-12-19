"""거래 데이터와 입력 검증."""
from dataclasses import dataclass
from datetime import date
import re


class AppError(ValueError):
    """사용자에게 해결 방법을 안내할 수 있는 오류."""


# 실제 달력에 있는 날짜이며 YYYY-MM-DD 형식인지 확인한다.
def valid_date(value: str) -> str:
    try:
        parsed = date.fromisoformat(value)
        if parsed.isoformat() != value:
            raise ValueError
    except (ValueError, TypeError):
        raise AppError("날짜 형식이 올바르지 않습니다. 예: 2026-12-19") from None
    return value


def valid_month(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}", value):
        raise AppError("월은 YYYY-MM 형식으로 입력하세요.")
    valid_date(value + "-01")
    return value


def positive_amount(value: object) -> int:
    if isinstance(value, bool) or not re.fullmatch(r"[0-9]+", str(value).strip()):
        raise AppError("금액은 0보다 큰 정수여야 합니다.")
    amount = int(str(value).strip())
    if amount <= 0:
        raise AppError("금액은 0보다 큰 정수여야 합니다.")
    return amount


def category_name(value: str) -> str:
    name = value.strip().casefold()
    if not name or len(name) > 50 or any(char in name for char in "\r\n"):
        raise AppError("카테고리는 줄바꿈 없이 1~50자로 입력하세요.")
    return name


def transaction_type(value: str) -> str:
    kind = value.strip().lower()
    if kind not in ("income", "expense"):
        raise AppError("타입은 income 또는 expense여야 합니다.")
    return kind


def parse_tags(value: str | None) -> tuple[str, ...]:
    return tuple(dict.fromkeys(tag.strip() for tag in (value or "").split(",") if tag.strip()))


# 저장할 거래의 필드와 기본값을 정의한다.
@dataclass(frozen=True)
class Transaction:
    id: str
    type: str
    date: str
    amount: int
    category: str
    memo: str = ""
    tags: tuple[str, ...] = ()
    recurring_key: str = ""

    @classmethod
    def from_record(cls, record: dict) -> "Transaction":
        return cls(**{**record, "tags": tuple(record.get("tags", ()))})

    @property
    def order_key(self) -> tuple[str, str]:
        return self.date, self.id

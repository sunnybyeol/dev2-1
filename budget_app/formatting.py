"""한글의 표시 폭을 고려한 콘솔 표 출력."""
from collections.abc import Iterable
import unicodedata

from .models import Transaction


# 한글과 영문이 콘솔에서 차지하는 폭의 차이를 반영한다.
def display_width(text: str) -> int:
    return sum(0 if unicodedata.combining(char) else
               2 if unicodedata.east_asian_width(char) in ("W", "F") else 1
               for char in text)


def fit(text: object, width: int) -> str:
    value = str(text).replace("\n", " ").replace("\r", " ")
    result = ""
    for char in value:
        if display_width(result + char) > width:
            break
        result += char
    return result + " " * (width - display_width(result))


def print_transactions(items: Iterable[Transaction]) -> int:
    widths = (36, 10, 7, 14, 12, 22, 16)
    headings = ("ID", "날짜", "타입", "카테고리", "금액", "메모", "태그")
    print(" | ".join(fit(value, width) for value, width in zip(headings, widths)))
    print("-" * (sum(widths) + 3 * (len(widths) - 1)))
    count = 0
    for item in items:
        values = (item.id, item.date, item.type, item.category, f"{item.amount:,}", item.memo, ",".join(item.tags))
        print(" | ".join(fit(value, width) for value, width in zip(values, widths)))
        count += 1
    if not count:
        print("조건에 맞는 거래가 없습니다.")
    return count

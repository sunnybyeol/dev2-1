"""용돈 기입장 명령행 인터페이스."""
import argparse
from calendar import monthrange
from datetime import date
from itertools import islice
from pathlib import Path

from .decorators import handle_errors, log_execution, timed
from .exchange import export_csv, import_csv
from .formatting import print_transactions
from .models import AppError, valid_month, valid_date, transaction_type, positive_amount
from .service import BudgetService
from .storage import DataStore


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        raise AppError(message)


def configure(parser: Parser, root: bool = False) -> Parser:
    parser.add_argument("-h", "-help", "--help", action="help", help="사용법 표시")
    parser.add_argument("-time", "--time", action="store_true", default=False if root else argparse.SUPPRESS,
                        help="명령 실행 시간 표시")
    parser.add_argument("-data-dir", "--data-dir", type=Path,
                        default=Path("data") if root else argparse.SUPPRESS,
                        help="JSONL 저장 폴더 (기본값 data)")
    return parser


def subcommand(subparsers, name: str, help_text: str) -> Parser:
    return configure(subparsers.add_parser(name, help=help_text, add_help=False))


def option(parser: Parser, name: str, **kwargs) -> None:
    parser.add_argument("-" + name, "--" + name, **kwargs)


def date_filters(parser: Parser) -> None:
    parser.add_argument("-from", "--from", dest="start", help="시작 날짜 YYYY-MM-DD")
    parser.add_argument("-to", "--to", dest="end", help="종료 날짜 YYYY-MM-DD")


# 명령별 옵션을 등록해 입력 형식을 한곳에서 관리한다.
def build_parser() -> Parser:
    parser = configure(Parser(prog="py -3 -m budget_app", add_help=False,
                              description="파일에 저장하는 용돈 기입장"), root=True)
    commands = parser.add_subparsers(dest="command", required=True)
    subcommand(commands, "add", "거래를 대화형으로 추가")
    listing = subcommand(commands, "list", "최신 거래 조회")
    option(listing, "limit", type=int, default=20, help="표시할 최대 건수")
    search = subcommand(commands, "search", "조건에 맞는 거래 조회")
    option(search, "limit", type=int, help="표시할 최대 건수")
    date_filters(search)
    for name in ("category", "type", "q", "tag"):
        option(search, name)
    summary = subcommand(commands, "summary", "월별 수입·지출 요약")
    option(summary, "month", required=True)
    option(summary, "top", type=int, default=3)
    update = subcommand(commands, "update", "옵션으로 거래 수정")
    option(update, "id", required=True)
    for name in ("date", "type", "category", "amount", "memo", "tags"):
        option(update, name)
    deletion = subcommand(commands, "delete", "거래 삭제")
    option(deletion, "id", required=True)
    budget = subcommand(commands, "budget", "월 예산 관리")
    budget_commands = budget.add_subparsers(dest="action", required=True)
    budget_set = subcommand(budget_commands, "set", "월 예산 저장")
    option(budget_set, "month", required=True)
    option(budget_set, "amount", required=True)
    budget_show = subcommand(budget_commands, "show", "예산 조회")
    option(budget_show, "month")
    budget_list = subcommand(budget_commands, "list", "월 예산 목록")
    option(budget_list, "month")
    category = subcommand(commands, "category", "카테고리 관리")
    category_commands = category.add_subparsers(dest="action", required=True)
    cat_add = subcommand(category_commands, "add", "카테고리 추가")
    option(cat_add, "name", help="생략하면 대화형으로 입력")
    subcommand(category_commands, "list", "카테고리 목록")
    cat_remove = subcommand(category_commands, "remove", "카테고리 삭제")
    option(cat_remove, "name", required=True)
    importing = subcommand(commands, "import", "CSV 거래 가져오기")
    importing.add_argument("-from", "--from", dest="path", type=Path, required=True)
    exporting = subcommand(commands, "export", "조건에 맞는 거래를 CSV로 저장")
    option(exporting, "out", type=Path, required=True)
    option(exporting, "month")
    date_filters(exporting)
    subcommand(commands, "backup", "저장 파일을 타임스탬프 ZIP으로 백업")
    recurring = subcommand(commands, "recurring", "월 반복 거래 관리")
    recurring_commands = recurring.add_subparsers(dest="action", required=True)
    rule_add = subcommand(recurring_commands, "add", "반복 규칙 추가")
    for name in ("type", "category", "amount", "day"):
        option(rule_add, name, required=True)
    option(rule_add, "start", default=date.today().strftime("%Y-%m"), help="시작 월")
    option(rule_add, "memo", default="")
    option(rule_add, "tags", default="")
    subcommand(recurring_commands, "list", "반복 규칙 목록")
    rule_remove = subcommand(recurring_commands, "remove", "반복 규칙 삭제")
    option(rule_remove, "id", required=True)
    generate = subcommand(recurring_commands, "generate", "지정한 월의 반복 거래 생성")
    option(generate, "month", required=True)
    return parser


# 입력받은 값을 서비스에 전달해 검증과 저장을 맡긴다.
def ask_valid(label, validate, default=None):
    """잘못 입력한 항목만 다시 입력받는다."""
    while True:
        value = input(label).strip()
        try:
            return validate(value or default or "")
        except AppError as error:
            print(f"[오류] {error}")


def interactive_add(service: BudgetService) -> None:
    today = date.today().isoformat()
    date_value = ask_valid(f"날짜 YYYY-MM-DD [{today}]: ", valid_date, today)
    kind = ask_valid("타입 (income/expense): ", transaction_type)
    print("카테고리:", ", ".join(service.categories()) or "없음")
    category = ask_valid("카테고리: ", service.require_category)
    amount = ask_valid("금액 (양수 정수): ", positive_amount)
    memo = input("메모 (선택): ").strip()
    tags = input("태그 (쉼표 구분, 선택): ")
    item = service.create(date_value, kind, category, amount, memo, tags)
    print(f"[저장 완료] id={item.id}")


def show_summary(service: BudgetService, month: str, top: int) -> None:
    result = service.summary(month, top)
    if not result["count"]:
        print(f"{month} 데이터 없음")
    print(f"총 수입: {result['income']:,}원")
    print(f"총 지출: {result['expense']:,}원")
    print(f"잔액: {result['balance']:,}원")
    if result["budget"] is not None:
        budget = result["budget"]
        usage = result["expense"] / budget * 100
        print(f"예산: {budget:,}원 (사용률 {usage:.1f}%)")
        if result["expense"] > budget:
            print(f"[경고] 예산을 {result['expense'] - budget:,}원 초과했습니다.")
    if result["top"]:
        print(f"지출 TOP {top}")
        for index, (category, amount) in enumerate(result["top"], 1):
            print(f"{index}) {category} {amount:,}원")


@timed
@log_execution
@handle_errors
def execute(args: argparse.Namespace) -> int:
    store = DataStore(args.data_dir)
    service = BudgetService(store)
    command = args.command
    if command == "add":
        interactive_add(service)
    elif command == "list":
        if args.limit <= 0:
            raise AppError("limit은 1 이상이어야 합니다.")
        print_transactions(islice(service.search(), args.limit))
    elif command == "search":
        if args.limit is not None and args.limit <= 0:
            raise AppError("limit은 1 이상이어야 합니다.")
        matches = service.search(args.start, args.end, args.category, args.type, args.q, args.tag)
        print_transactions(islice(matches, args.limit) if args.limit is not None else matches)
    elif command == "summary":
        show_summary(service, args.month, args.top)
    elif command == "update":
        changes = {name: getattr(args, name) for name in
                   ("date", "type", "category", "amount", "memo", "tags")
                   if getattr(args, name) is not None}
        item = service.update(args.id, changes)
        print(f"[수정 완료] id={item.id}")
    elif command == "delete":
        store.transactions.delete(args.id)
        print(f"[삭제 완료] id={args.id}")
    elif command == "budget":
        if args.action == "set":
            amount = service.set_budget(args.month, args.amount)
            print(f"[저장 완료] {args.month} 예산 {amount:,}원")
        else:
            month = valid_month(args.month) if args.month else None
            rows = [row for row in service.budgets() if not month or row["month"] == month]
            for row in rows:
                print(f"{row['month']} | {row['amount']:,}원")
            if not rows:
                print("설정된 예산이 없습니다.")
    elif command == "category":
        if args.action == "add":
            name = service.add_category(args.name or input("카테고리명: "))
            print(f"[저장 완료] category={name}")
        elif args.action == "remove":
            print(f"[삭제 완료] category={service.remove_category(args.name)}")
        else:
            print("\n".join("- " + name for name in service.categories()) or "카테고리가 없습니다.")
    elif command == "import":
        imported, skipped, messages = import_csv(service, args.path)
        for message in messages:
            print(f"[건너뜀] {message}")
        print(f"[완료] imported={imported}, skipped={skipped}")
    elif command == "export":
        if args.month:
            if args.start or args.end:
                raise AppError("month와 날짜 범위는 함께 지정하지 마세요.")
            month = valid_month(args.month)
            year, number = map(int, month.split("-"))
            start, end = month + "-01", f"{month}-{monthrange(year, number)[1]:02d}"
        else:
            if not args.start or not args.end:
                raise AppError("month 또는 from과 to를 함께 지정하세요.")
            start, end = args.start, args.end
        count = export_csv(service.search(start, end), args.out, store.directory)
        print(f"[완료] {args.out} ({count} records)")
    elif command == "backup":
        print(f"[백업 완료] {store.backup()}")
    elif command == "recurring":
        if args.action == "add":
            rule = service.add_recurring(args.type, args.category, args.amount, args.day,
                                         args.start, args.memo, args.tags)
            print(f"[저장 완료] id={rule['id']}")
        elif args.action == "remove":
            service.remove_recurring(args.id)
            print(f"[삭제 완료] id={args.id}")
        elif args.action == "generate":
            created, skipped = service.generate_recurring(args.month)
            print(f"[완료] 생성={created}, 이미 존재={skipped}")
        else:
            rules = list(store.recurring.rows())
            for rule in rules:
                print(f"{rule['id']} | {rule['start']}부터 매월 {rule['day']}일 | "
                      f"{rule['type']} | {rule['category']} | {rule['amount']:,}원")
            if not rules:
                print("반복 규칙이 없습니다.")
    return 0


@handle_errors
def main() -> int:
    args = build_parser().parse_args()
    return execute(args)

"""명령 실행에 공통으로 적용하는 오류 처리."""
from datetime import datetime
from functools import wraps
from time import perf_counter
import csv
import sys
from typing import Callable

from .models import AppError


# 명령에서 발생한 입력 및 파일 오류를 같은 방식으로 안내한다.
def handle_errors(function: Callable) -> Callable:
    @wraps(function)
    def wrapper(*args, **kwargs) -> int:
        try:
            return function(*args, **kwargs)
        except (EOFError, KeyboardInterrupt):
            print("입력이 중단되었습니다. 명령을 다시 실행하세요.", file=sys.stderr)
            return 130
        except (OSError, UnicodeError, csv.Error) as error:
            print(f"[파일 오류] {error}", file=sys.stderr)
            print("[힌트] 파일 경로, 접근 권한, UTF-8 인코딩과 CSV 형식을 확인하세요.", file=sys.stderr)
            return 3
        except (ValueError, TypeError, KeyError) as error:
            print(f"[입력 오류] {error}", file=sys.stderr)
            print("[힌트] 날짜, 금액, 카테고리와 명령 옵션을 확인하세요. -help로 사용법을 볼 수 있습니다.", file=sys.stderr)
            return 2
    return wrapper

from datetime import datetime
from datetime import datetime
from functools import wraps
from time import perf_counter
from time import perf_counter


def timed(function: Callable) -> Callable:
    """-time 옵션을 지정한 명령의 소요 시간을 표시한다."""
    @wraps(function)
    def wrapper(args, *positional, **keywords):
        start = perf_counter()
        try:
            return function(args, *positional, **keywords)
        finally:
            if getattr(args, "time", False):
                print(f"[실행 시간] {perf_counter() - start:.4f}초", file=sys.stderr)
    return wrapper


def log_execution(function: Callable) -> Callable:
    """거래 내용은 제외하고 명령 이름과 종료 코드만 기록한다."""
    @wraps(function)
    def wrapper(args, *positional, **keywords):
        result = function(args, *positional, **keywords)
        try:
            directory = args.data_dir
            directory.mkdir(parents=True, exist_ok=True)
            with (directory / "app.log").open("a", encoding="utf-8") as log:
                log.write(f"{datetime.now().isoformat(timespec='seconds')} command={args.command} exit={result}\n")
        except OSError as error:
            print(f"[로그 경고] {error}", file=sys.stderr)
        return result
    return wrapper

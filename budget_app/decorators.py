"""명령 실행에 공통으로 적용하는 오류 처리."""
from functools import wraps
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
        except (ValueError, TypeError, KeyError, OSError, UnicodeError, csv.Error) as error:
            print(f"[오류] {error}", file=sys.stderr)
            print("[힌트] 입력값과 파일 경로를 확인하세요. 명령별 -help로 사용법을 볼 수 있습니다.", file=sys.stderr)
            return 1
        except (EOFError, KeyboardInterrupt):
            print("\n[오류] 입력이 중단되었습니다. 명령을 다시 실행하세요.", file=sys.stderr)
            return 1
    return wrapper

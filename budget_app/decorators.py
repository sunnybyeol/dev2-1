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

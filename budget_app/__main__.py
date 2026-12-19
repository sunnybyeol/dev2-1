"""py -3 -m budget_app 실행 진입점."""
from .cli import main

if __name__ == "__main__":
    # CLI 종료 코드를 운영체제에 전달한다.
    raise SystemExit(main())

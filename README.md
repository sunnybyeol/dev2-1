# 나만의 용돈 기입장

Python 표준 라이브러리만 사용하는 콘솔 가계부입니다. 수입과 지출을 파일에 저장하고 검색, 월별 요약, 예산, 카테고리, CSV 입출력을 제공합니다.

## 실행 방법

Python 3.10 이상을 설치한 뒤 이 저장소 폴더에서 실행합니다. 별도 pip 설치는 필요 없습니다.

    py -3 -m budget_app -help
    py -3 -m budget_app add
    py -3 -m budget_app list -limit 5

Windows에서 각 명령 뒤에 -help를 붙이면 사용법을 볼 수 있습니다. 옵션은 -month와 --month처럼 두 표기를 모두 지원합니다.

## 프로그램 처리 흐름

1. `py -3 -m budget_app add`를 실행하면 `budget_app/__main__.py`가 `cli.py`의 `main()`을 호출합니다. CLI는 명령과 옵션을 해석하고 저장 폴더를 정합니다.
2. `cli.py`의 `interactive_add()`가 날짜, 타입, 카테고리, 금액 등을 입력받아 `service.py`의 `BudgetService.create()`에 전달합니다. 대화형 입력과 CSV 가져오기에 같은 규칙을 적용하기 위한 구조입니다.
3. `models.py`가 날짜와 금액 등을 검증하고, 서비스가 등록된 카테고리를 확인한 뒤 `Transaction`을 만듭니다. 잘못된 입력은 저장 전에 오류로 안내합니다.
4. `storage.py`의 `TransactionRepository.save()`가 거래를 날짜와 ID 순으로 합쳐 `transactions.jsonl`에 저장합니다. 임시 파일에 쓴 뒤 교체해 쓰기 도중 기존 파일이 손상될 가능성을 줄입니다.
5. 목록과 검색은 저장소에서 거래를 한 줄씩 읽고 서비스에서 조건을 적용합니다. `formatting.py`가 한글 폭을 고려해 표를 출력합니다. 월별 요약은 서비스가 거래를 합산하고 월 예산과 비교합니다.

### 저장 파일을 나눈 위치와 이유

`budget_app/storage.py`의 `DataStore.__init__()`에 있는 `initial`에서 파일 이름과 초기 내용을 지정합니다. 파일이 없을 때만 생성하며, 바로 아래의 `self.transactions`, `self.categories`, `self.budgets`가 각 파일에 연결됩니다.

- `transactions.jsonl`에는 수입과 지출 거래를 저장합니다. 거래가 늘어나도 한 줄씩 읽어 검색하고 합산할 수 있습니다.
- `categories.jsonl`에는 사용 가능한 카테고리 이름을 저장합니다. 거래를 추가할 때 등록 여부를 확인하고, 카테고리 목록은 거래와 별도로 관리합니다.
- `budgets.jsonl`에는 월과 예산 금액을 저장합니다. 월별 예산을 바꿀 때 거래 내역을 수정할 필요가 없습니다.
- `recurring.jsonl`에는 반복 거래 규칙을 저장합니다. 규칙과 실제로 생성된 거래를 구분해 관리합니다.

서로 다른 정보를 분리하면 필요한 파일만 읽거나 갱신하기 쉽습니다. 백업 명령은 네 파일을 함께 ZIP에 담습니다.

## 저장 파일

기본 폴더는 현재 위치의 data입니다. 첫 실행에서 파일이 생성되고 기본 카테고리 food, transport, rent, salary, etc가 등록됩니다.

| 파일 | 내용 |
| --- | --- |
| transactions.jsonl | 거래 ID, 날짜, 타입, 금액, 카테고리, 메모, 태그 |
| categories.jsonl | 등록된 카테고리 |
| budgets.jsonl | 월별 예산 |
| recurring.jsonl | 월 반복 규칙 |
| backups/*.zip | 네 JSONL 파일의 백업 |

각 JSONL 파일은 UTF-8로 한 줄에 JSON 객체 하나를 저장합니다. 폴더를 바꾸려면 명령 앞에 -data-dir을 지정합니다.

    py -3 -m budget_app -data-dir my-data list

## 주요 명령

    py -3 -m budget_app add
    py -3 -m budget_app list -limit 10
    py -3 -m budget_app search -from 2026-12-01 -to 2026-12-31 -type expense -category food -q 점심 -tag meal
    py -3 -m budget_app summary -month 2026-12 -top 3
    py -3 -m budget_app budget set -month 2026-12 -amount 500000
    py -3 -m budget_app budget show -month 2026-12
    py -3 -m budget_app category add -name coffee
    py -3 -m budget_app category list
    py -3 -m budget_app category remove -name coffee

add는 날짜, 타입, 카테고리, 금액, 메모, 태그를 순서대로 입력받고 저장한 ID를 출력합니다. 날짜는 YYYY-MM-DD, 타입은 income 또는 expense, 금액은 양수 정수입니다. 사용 중인 카테고리는 삭제할 수 없습니다.

수정은 옵션 방식으로 고정했습니다. list로 확인한 실제 ID를 넣으세요. 지정하지 않은 필드는 유지됩니다.

    py -3 -m budget_app update -id TX-실제ID -amount 18000 -memo 점심
    py -3 -m budget_app delete -id TX-실제ID

summary는 총수입, 총지출, 잔액, 지출 카테고리 TOP N을 표시합니다. 예산이 있으면 사용률을 표시하고 초과 시 경고합니다.

## CSV 가져오기와 내보내기

    py -3 -m budget_app export -out december.csv -month 2026-12
    py -3 -m budget_app export -out range.csv -from 2026-12-01 -to 2026-12-31
    py -3 -m budget_app import -from december.csv

내보내기는 월 또는 시작일과 종료일이 필요합니다. 가져오기는 등록된 카테고리만 허용하고 잘못된 행은 건너뛰며 건수를 표시합니다. CSV는 UTF-8, 헤더 포함 형식입니다.

| column | 필수 | 형식 |
| --- | --- | --- |
| date | Y | YYYY-MM-DD |
| type | Y | income 또는 expense |
| category | Y | 등록된 카테고리 |
| amount | Y | 양수 정수 |
| memo | N | 문자열 |
| tags | N | 쉼표로 구분한 문자열 |

예시 CSV

    date,type,category,amount,memo,tags
    2026-12-15,expense,food,15000,점심,"meal,lunch"

## 보너스 기능

### 1. 백업

    py -3 -m budget_app backup

data/backups에 시각과 고유 문자열이 붙은 ZIP 파일을 만듭니다. 복구할 때는 ZIP의 네 JSONL 파일을 새 폴더에 풀고 -data-dir로 그 폴더를 지정해 확인하세요. 기존 데이터를 덮어쓰기 전에 별도 백업을 보관하세요.

### 2. 반복 내역

    py -3 -m budget_app recurring add -type expense -category rent -amount 500000 -day 1 -start 2026-12 -memo 월세
    py -3 -m budget_app recurring list
    py -3 -m budget_app recurring generate -month 2027-01
    py -3 -m budget_app recurring remove -id RC-실제ID

generate는 지정한 월에 시작된 규칙의 거래를 자동 생성합니다. 같은 규칙과 월은 중복 생성하지 않습니다. 해당 월에 지정일이 없으면 마지막 날을 사용합니다. 생성한 거래를 삭제한 뒤 다시 실행하면 다시 생성됩니다.

### 3. 표 정렬

formatting.py가 한글 표시 폭을 고려해 열을 정렬합니다. list와 search에서 같은 표 형식을 사용합니다.

### 4. 원자적 저장

storage.py는 수정된 내용을 같은 폴더의 임시 파일에 기록하고 쓰기가 끝나면 os.replace로 교체합니다. 쓰기 도중 오류가 발생하면 기존 파일을 유지합니다.

## 코드 구성

- budget_app/cli.py는 명령과 대화형 입력을 처리합니다.
- budget_app/models.py는 Transaction 데이터 클래스와 입력 검증을 담당합니다.
- budget_app/service.py는 거래, 예산, 카테고리, 반복 규칙을 처리합니다.
- budget_app/storage.py는 JSONL 파일 입출력과 백업을 담당합니다.
- budget_app/exchange.py는 CSV 입출력을 담당합니다.
- budget_app/decorators.py는 공통 오류 처리 데코레이터를 제공합니다.
- budget_app/formatting.py는 콘솔 표를 출력합니다.

거래 파일은 날짜와 ID 내림차순으로 저장합니다. iter_transactions()는 yield로 한 줄씩 읽으며 검색과 목록 출력에서 파일 전체를 메모리에 올리지 않습니다. handle_errors 데코레이터는 오류 원인과 해결 힌트를 출력하고 오류 종료 코드 1을 반환합니다. 정상 종료 코드는 0입니다.

## 테스트

    py -3 -m unittest discover -s tests

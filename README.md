# 나만의 용돈 기입장

Python 표준 라이브러리만 사용하는 콘솔 가계부입니다. 수입과 지출을 파일에 저장하고 검색, 월별 요약, 예산, 카테고리, CSV 입출력을 제공합니다.

## 처음 사용하는 사람을 위한 안내

용돈 기입장은 수입과 지출을 날짜별로 적고, 한 달에 얼마나 썼는지 확인하는 터미널 프로그램입니다. 거래 내역, 카테고리, 월 예산을 각각 파일에 저장하므로 프로그램을 다시 열어도 기록이 남습니다.

| 궁금한 점 | 읽을 곳 |
| --- | --- |
| 처음 실행하려면 | [따라 하기](#따라-하기) |
| 파일이 어떻게 연결되나 | [프로그램 처리 흐름](#프로그램-처리-흐름) |
| 데이터는 어디에 저장되나 | [저장 파일](#저장-파일) |
| 오류는 어떻게 확인하나 | [오류와 종료 코드](#오류와-종료-코드) |
| 기능을 어떻게 검증했나 | [보완 테스트](#보완-테스트) |

## 명령 목록

저장소 폴더에서 `py -m budget_app` 뒤에 아래 명령을 붙입니다. 예시는 연습용 `demo-data` 폴더를 사용합니다. `-data-dir`을 생략하면 기본 `data` 폴더를 사용합니다.

| 명령 | 주요 옵션 | 설명 |
| --- | --- | --- |
| `add` | 없음 | 날짜, 타입, 카테고리, 금액, 메모, 태그를 입력해 거래 추가 |
| `list` | `-limit N` | 최신 거래 조회, 기본 20건 |
| `search` | `-from`, `-to`, `-category`, `-type`, `-q`, `-tag`, `-limit` | 조건을 조합해 거래 검색 |
| `update` | `-id ID`, `-date`, `-type`, `-category`, `-amount`, `-memo`, `-tags` | 지정한 거래의 필드 수정 |
| `delete` | `-id ID` | 지정한 거래 삭제 |
| `summary` | `-month YYYY-MM`, `-top N` | 월별 수입·지출·잔액과 지출 상위 항목 조회 |
| `budget set` | `-month YYYY-MM`, `-amount 금액` | 월 예산 저장 |
| `budget show`, `budget list` | `-month YYYY-MM` 선택 | 한 달 또는 전체 예산 조회 |
| `category add` | `-name 이름` 선택 | 카테고리 추가, 이름 생략 시 입력 |
| `category list` | 없음 | 카테고리 조회 |
| `category remove` | `-name 이름` | 사용하지 않는 카테고리 삭제 |
| `export` | `-out 파일`, `-month YYYY-MM` 또는 `-from`과 `-to` | 거래를 CSV로 내보내기 |
| `import` | `-from 파일` | CSV에서 거래 가져오기 |
| `backup` | 없음 | 저장 파일을 ZIP으로 백업 |
| `recurring add` | `-type`, `-category`, `-amount`, `-day`, 선택 `-start`, `-memo`, `-tags` | 월 반복 규칙 추가 |
| `recurring list` | 없음 | 반복 규칙 조회 |
| `recurring generate` | `-month YYYY-MM` | 해당 월의 반복 거래 생성 |
| `recurring remove` | `-id ID` | 반복 규칙 삭제 |

날짜 옵션은 `YYYY-MM-DD`, 월은 `YYYY-MM` 형식입니다. 타입은 `income` 또는 `expense`입니다. `-help`는 전체 또는 개별 명령의 사용법을 표시합니다. `-time`을 붙이면 실행 시간을 확인할 수 있습니다. 긴 옵션 표기인 `--limit`, `--month` 등도 사용할 수 있습니다.

### 명령 사용 예시

~~~powershell
py -m budget_app -help
py -m budget_app add -help
py -m budget_app -data-dir demo-data category list
py -m budget_app -data-dir demo-data category add -name coffee
py -m budget_app -data-dir demo-data add
py -m budget_app -data-dir demo-data list -limit 5
py -m budget_app -data-dir demo-data search -category food -limit 5
py -m budget_app -data-dir demo-data summary -month 2026-12 -top 3 -time
py -m budget_app -data-dir demo-data budget set -month 2026-12 -amount 500000
py -m budget_app -data-dir demo-data budget show -month 2026-12
py -m budget_app -data-dir demo-data export -out december.csv -month 2026-12
py -m budget_app -data-dir demo-data backup
~~~

`update`와 `delete`에는 `list`에서 확인한 실제 거래 ID를 넣습니다. `delete`는 실행하면 거래를 삭제하므로 필요하면 먼저 백업하세요. `import`는 같은 CSV를 다시 가져오면 거래가 중복될 수 있습니다.

~~~powershell
py -m budget_app -data-dir demo-data update -id TX-실제ID -amount 18000 -memo 점심
py -m budget_app -data-dir demo-data delete -id TX-실제ID
py -m budget_app -data-dir demo-data import -from december.csv
py -m budget_app -data-dir demo-data recurring add -type expense -category rent -amount 500000 -day 1 -start 2026-12
py -m budget_app -data-dir demo-data recurring list
py -m budget_app -data-dir demo-data recurring generate -month 2027-01
py -m budget_app -data-dir demo-data recurring remove -id RC-실제ID
~~~

반복 규칙과 거래 ID는 조회 결과에 표시된 값으로 바꾸세요. `category remove -name coffee`는 해당 카테고리를 사용하는 거래나 규칙이 없는지 확인한 뒤 실행하세요.

## 따라 하기

Windows PowerShell에서 저장소 폴더로 이동합니다. 아래 예시는 실제 기록과 섞이지 않도록 `demo-data`라는 별도 폴더를 사용합니다. 이 폴더는 처음 명령을 실행할 때 만들어집니다. 기본 저장 폴더를 쓰려면 `-data-dir demo-data`를 생략하세요.

```powershell
cd C:\dev\dev2-1
py --version
```

Python 3.10 이상인지 확인합니다. 별도 패키지 설치는 필요 없습니다. 다음 출력은 임시 폴더에서 실행한 예시이며 거래 ID와 실행 시간은 매번 달라집니다.

### 1. 기본 카테고리 확인

```powershell
py -m budget_app -data-dir demo-data category list
```

```text
- etc
- food
- rent
- salary
- transport
```

첫 실행에서 기본 카테고리가 만들어집니다. 거래를 입력할 때는 등록된 이름을 사용합니다. 새 이름이 필요하면 `category add -name coffee`처럼 추가합니다.

### 2. 수입과 지출 입력

```powershell
py -m budget_app -data-dir demo-data add
```

질문에 차례로 날짜, 타입, 카테고리, 금액, 메모, 태그를 입력합니다. 아래 값으로 지출을 등록하고, 같은 명령을 다시 실행해 수입도 등록해 보세요.

| 입력 | 지출 예시 | 수입 예시 |
| --- | --- | --- |
| 날짜 | 2026-12-15 | 2026-12-01 |
| 타입 | expense | income |
| 카테고리 | food | salary |
| 금액 | 15000 | 100000 |
| 메모 | 점심 | 급여 |
| 태그 | meal | Enter |

저장되면 `[저장 완료] id=TX-...`가 표시됩니다. 날짜나 금액이 잘못되면 해당 항목을 다시 묻습니다. ID는 나중에 수정하거나 삭제할 거래를 찾을 때 사용합니다.

### 3. 최근 거래와 검색 결과 확인

```powershell
py -m budget_app -data-dir demo-data list -limit 2
```

```text
ID                                   | 날짜       | 타입    | 카테고리       | 금액         | 메모                   | 태그
---------------------------------------------------------------------------------------------------------------------------------------
TX-932572ab2bbb453099b087e96664ad2b  | 2026-12-15 | expense | food           | 15,000       | 점심                   | meal
TX-c2095b6037c14f40863026f63b44c2bb  | 2026-12-01 | income  | salary         | 100,000      | 급여                   |
```

날짜가 늦은 거래부터 최대 두 건을 표시합니다. 다음 명령은 food 카테고리에서 최대 한 건을 찾습니다.

```powershell
py -m budget_app -data-dir demo-data search -category food -limit 1
```

```text
ID                                   | 날짜       | 타입    | 카테고리       | 금액         | 메모                   | 태그
---------------------------------------------------------------------------------------------------------------------------------------
TX-932572ab2bbb453099b087e96664ad2b  | 2026-12-15 | expense | food           | 15,000       | 점심                   | meal
```

날짜 범위는 `-from`, `-to`로 지정하고 메모는 `-q`, 태그는 `-tag`로 찾습니다. 여러 조건을 주면 모두 만족하는 거래가 표시됩니다.

### 4. 월 예산 설정과 조회

```powershell
py -m budget_app -data-dir demo-data budget set -month 2026-12 -amount 10000
```

```text
[저장 완료] 2026-12 예산 10,000원
```

```powershell
py -m budget_app -data-dir demo-data budget list
```

```text
2026-12 | 10,000원
```

같은 월에 예산을 다시 설정하면 해당 월의 금액이 바뀝니다.

### 5. 월별 요약 확인

```powershell
py -m budget_app -data-dir demo-data summary -month 2026-12 -top 3
```

```text
총 수입: 100,000원
총 지출: 15,000원
잔액: 85,000원
예산: 10,000원 (사용률 150.0%)
[경고] 예산을 5,000원 초과했습니다.
지출 TOP 3
1) food 15,000원
```

위 예시에서 잔액은 100,000원에서 15,000원을 뺀 85,000원입니다. 지출이 예산 10,000원의 150%여서 5,000원 초과 경고가 나옵니다. `-time`을 붙이면 실행 시간도 표준 오류로 표시합니다.

```powershell
py -m budget_app -data-dir demo-data summary -month 2026-12 -time
```

```text
[실행 시간] 0.0016초
```

### 6. 수정과 삭제

먼저 `list`에서 자신의 거래 ID를 확인합니다. 아래 `TX-실제ID`를 조회한 ID로 바꿔 실행하세요. 수정할 항목만 옵션으로 전달합니다.

```powershell
py -m budget_app -data-dir demo-data update -id TX-실제ID -amount 18000 -memo 점심
```

```powershell
py -m budget_app -data-dir demo-data delete -id TX-실제ID
```

삭제 명령은 해당 거래를 파일에서 제거하므로 필요하면 먼저 백업하세요.

### 7. CSV와 백업

```powershell
py -m budget_app -data-dir demo-data export -out december.csv -month 2026-12
```

```powershell
py -m budget_app -data-dir demo-data import -from december.csv
```

내보내기는 월 또는 시작일과 종료일을 지정합니다. 가져오기는 CSV를 새 거래로 추가하므로 같은 파일을 다시 가져오면 중복 거래가 생길 수 있습니다. 파일 형식과 오류 처리 기준은 [CSV 오류와 저장 정책](#csv-오류와-저장-정책)을 참고하세요.

```powershell
py -m budget_app -data-dir demo-data backup
```

백업은 저장 폴더의 `backups`에 ZIP으로 생성됩니다. 복구 방법은 [저장 충돌과 복구](#저장-충돌과-복구)에 정리했습니다.

## 기능별 코드 찾기

| 기능 | 시작 위치 | 처리 내용 |
| --- | --- | --- |
| 명령과 입력 | `budget_app/cli.py` | 옵션을 읽고 대화형 입력을 받음 |
| 입력 검증 | `budget_app/models.py` | 날짜, 금액, 타입, 카테고리 이름을 확인 |
| 거래와 예산 | `budget_app/service.py` | 등록 카테고리 확인, 검색, 월별 합산 |
| 파일 저장 | `budget_app/storage.py` | JSONL 읽기·교체, 반복 규칙 파일과 백업 |
| CSV | `budget_app/exchange.py` | CSV 헤더와 행을 확인하고 내보내기 |
| 출력 | `budget_app/formatting.py` | 한글 표시 폭을 고려한 표 출력 |
| 공통 처리 | `budget_app/decorators.py` | 오류 안내, 실행 시간, 명령 로그 |

예를 들어 `add`는 CLI 입력을 서비스에 넘기고, 서비스가 검증된 거래를 저장소에 전달합니다. `summary`는 저장소에서 읽은 거래를 월별로 합산하고 예산과 비교합니다. 자세한 연결은 아래 처리 흐름 그림에서 확인할 수 있습니다.

## 실행 방법

Python 3.10 이상을 설치한 뒤 이 저장소 폴더에서 실행합니다.

    py -m budget_app -help
    py -m budget_app add
    py -m budget_app list -limit 5

Windows에서 각 명령 뒤에 -help를 붙이면 사용법을 볼 수 있습니다. 옵션은 -month와 --month처럼 두 표기를 모두 지원합니다.

## 프로그램 처리 흐름

아래 그림은 명령을 입력한 뒤 거래를 저장하거나 조회하는 흐름입니다. 왼쪽은 파일을 갱신하고 오른쪽은 저장된 거래를 읽습니다.

![용돈 기입장 프로그램 처리 흐름](img/processing-flow.svg)



1. `py -m budget_app add`를 실행하면 `budget_app/__main__.py`가 `cli.py`의 `main()`을 호출합니다. CLI는 명령과 옵션을 해석하고 저장 폴더를 정합니다.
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

    py -m budget_app -data-dir my-data list

## 주요 명령

    py -m budget_app add
    py -m budget_app list -limit 10
    py -m budget_app search -from 2026-12-01 -to 2026-12-31 -type expense -category food -q 점심 -tag meal
    py -m budget_app summary -month 2026-12 -top 3
    py -m budget_app budget set -month 2026-12 -amount 500000
    py -m budget_app budget show -month 2026-12
    py -m budget_app category add -name coffee
    py -m budget_app category list
    py -m budget_app category remove -name coffee

add는 날짜, 타입, 카테고리, 금액, 메모, 태그를 순서대로 입력받고 저장한 ID를 출력합니다. 날짜는 YYYY-MM-DD, 타입은 income 또는 expense, 금액은 양수 정수입니다. 사용 중인 카테고리는 삭제할 수 없습니다.

수정은 옵션 방식으로 고정했습니다. list로 확인한 실제 ID를 넣으세요. 지정하지 않은 필드는 유지됩니다.

    py -m budget_app update -id TX-실제ID -amount 18000 -memo 점심
    py -m budget_app delete -id TX-실제ID

summary는 총수입, 총지출, 잔액, 지출 카테고리 TOP N을 표시합니다. 예산이 있으면 사용률을 표시하고 초과 시 경고합니다.

## CSV 가져오기와 내보내기

    py -m budget_app export -out december.csv -month 2026-12
    py -m budget_app export -out range.csv -from 2026-12-01 -to 2026-12-31
    py -m budget_app import -from december.csv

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

    py -m budget_app backup

data/backups에 시각과 고유 문자열이 붙은 ZIP 파일을 만듭니다. 복구할 때는 ZIP의 네 JSONL 파일을 새 폴더에 풀고 -data-dir로 그 폴더를 지정해 확인하세요. 기존 데이터를 덮어쓰기 전에 별도 백업을 보관하세요.

### 2. 반복 내역

    py -m budget_app recurring add -type expense -category rent -amount 500000 -day 1 -start 2026-12 -memo 월세
    py -m budget_app recurring list
    py -m budget_app recurring generate -month 2027-01
    py -m budget_app recurring remove -id RC-실제ID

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

거래 파일은 날짜와 ID 내림차순으로 저장합니다. iter_transactions()는 yield로 한 줄씩 읽으며 검색과 목록 출력에서 파일 전체를 메모리에 올리지 않습니다. handle_errors 데코레이터는 오류 원인과 해결 힌트를 출력합니다. 종료 코드는 아래 표를 참고하세요.

## 테스트

    py -m unittest discover -s tests

## 실행 예시와 출력

아래는 임시 저장 폴더에서 실행한 예시입니다. ID와 기본 날짜는 실행할 때마다 달라집니다.

    py -m budget_app add

날짜에 `2026-12-15`, 타입에 `expense`, 카테고리에 `food`, 금액에 `15000`, 메모에 `점심`, 태그에 `meal`을 입력하면 다음과 같이 저장됩니다.

    [저장 완료] id=TX-26b87bc38b5148e1868e7cb10a414d14

같은 방식으로 100,000원 수입을 등록한 후 예산과 요약을 조회한 결과입니다.

    py -m budget_app budget set -month 2026-12 -amount 10000
    [저장 완료] 2026-12 예산 10,000원
    py -m budget_app budget show -month 2026-12
    2026-12 | 10,000원
    py -m budget_app summary -month 2026-12 -top 3
    총 수입: 100,000원
    총 지출: 15,000원
    잔액: 85,000원
    예산: 10,000원 (사용률 150.0%)
    [경고] 예산을 5,000원 초과했습니다.
    지출 TOP 3
    1) food 15,000원

`list`에서 ID를 확인하고 `update` 또는 `delete`에 전달합니다. `search -category food`는 해당 카테고리 거래를 조회하고, `export -out december.csv -month 2026-12`는 선택한 월을 CSV로 내보냅니다.

## 오류와 종료 코드

| 코드 | 의미 | 예시 |
| --- | --- | --- |
| 0 | 정상 완료 | 목록 조회 |
| 2 | 입력 또는 옵션 오류 | `list -limit 0` |
| 3 | 파일 읽기·쓰기, 인코딩 또는 CSV 구문 오류 | 없는 CSV 가져오기 |
| 130 | 사용자 입력 중단 | 입력 중 Ctrl+C 또는 EOF |

`decorators.py`의 `handle_errors`가 오류 종류에 맞는 힌트를 표준 오류로 출력합니다. 같은 데코레이터를 `cli.py`의 `main()`과 `execute()`에 적용해 옵션 해석과 명령 실행에서 재사용합니다. 반환값은 운영체제에 전달됩니다. PowerShell에서는 명령 실행 직후 `$LASTEXITCODE`로 확인할 수 있습니다.

## 모듈 호출과 클래스 책임

- `__main__.py`가 `cli.main()`을 호출하고 CLI가 옵션을 해석한 뒤 `execute()`에서 서비스를 호출합니다.
- `service.py`는 `models.py`의 검증 함수와 거래 클래스를 사용하고 `storage.py`에 읽기와 쓰기를 요청합니다.
- `exchange.py`는 CSV 행을 서비스의 거래 검증에 전달합니다. `formatting.py`는 전달받은 거래를 표시하고 `decorators.py`는 명령 오류를 안내합니다.

| 클래스 | 책임 | 분리 이유 |
| --- | --- | --- |
| Transaction | 거래 필드와 정렬 키 표현 | 데이터 표현을 명령과 분리 |
| BudgetService | 거래·예산·카테고리 규칙과 요약 | CLI와 CSV에 같은 규칙 적용 |
| JsonLines | JSONL 행 읽기와 교체 | 파일 형식을 서비스에서 분리 |
| TransactionRepository | 거래 검색·정렬·저장 | 거래 파일의 순서 유지 |
| DataStore | 파일 초기화와 백업 | 저장 위치와 파일 연결을 한곳에서 관리 |
| AppError | 입력 규칙 위반 설명 | 사용자 입력 오류를 구분 |

카테고리는 `models.category_name()`에서 앞뒤 공백을 제거하고 `casefold()`로 정규화합니다. 빈 이름, 줄바꿈, 50자 초과 이름은 거부합니다. `BudgetService.add_category()`는 정규화된 이름으로 중복을 검사합니다.

## 타입 힌트

예를 들어 `valid_date(value: str) -> str`는 문자열 날짜를 받아 검증된 문자열을 반환한다는 뜻입니다. `search(...) -> Iterator[Transaction]`은 거래를 하나씩 반환한다는 뜻입니다. 편집기와 정적 검사 도구가 잘못된 인자나 반환값을 찾는 데 도움이 됩니다. 실행 시 입력 검증은 별도 함수가 수행합니다.

## JSONL과 CSV 선택

| 형식 | 장점 | 한계 | 사용 위치 |
| --- | --- | --- | --- |
| JSONL | 행별 처리, 태그 배열 등 구조 표현 | 스프레드시트에서 바로 보기 불편 | 내부 저장 |
| CSV | 표 형태로 교환하기 쉽고 도구 지원이 넓음 | 쉼표와 줄바꿈 인용 처리 필요, 중첩 값 표현 제한 | 가져오기와 내보내기 |

내부 거래에는 태그와 반복 키가 있어 JSONL을 사용합니다. CSV는 외부 표와 교환할 때 사용하며 태그는 쉼표로 구분합니다.

## CSV 오류와 저장 정책

필수 헤더는 date, type, category, amount이며 memo와 tags는 선택입니다. 중복 또는 알 수 없는 헤더는 거부합니다. 열 개수가 다르거나 값 검증에 실패한 행은 번호와 이유를 출력하고 건너뜁니다.

`exchange.import_csv()`는 검증된 거래를 임시 목록에 모읍니다. 파일 읽기나 CSV 구문 분석이 실패하면 저장을 시작하지 않습니다. 읽기가 끝나면 `TransactionRepository.add_many()`가 기존 거래와 합쳐 임시 파일에 쓰고 교체합니다. 교체 전 쓰기 실패 시 기존 파일이 유지됩니다. 정상 행과 값 오류 행이 섞이면 정상 행만 저장합니다. 같은 CSV를 다시 가져오면 새 거래가 추가되므로 중복 여부를 확인하세요.

## 저장 충돌과 복구

`atomic_write()`는 같은 폴더에 임시 파일을 쓰고 flush와 fsync 후 os.replace로 교체합니다. 파일 하나의 교체가 완료되기 전에는 기존 파일을 유지합니다. 여러 파일을 하나의 작업으로 묶는 기능과 동시 실행 잠금은 없습니다. 두 프로그램이 동시에 같은 폴더에 쓰면 나중에 교체한 내용이 앞선 변경을 덮어쓸 수 있으므로 한 번에 하나만 실행하세요.

1. `py -m budget_app backup`으로 ZIP 백업을 만듭니다.
2. 복구할 ZIP의 네 JSONL 파일을 새 폴더 `restore-data`에 풉니다.
3. `py -m budget_app -data-dir restore-data list`와 `category list`를 같은 폴더 옵션으로 실행해 거래와 카테고리를 확인합니다.
4. `py -m budget_app -data-dir restore-data budget show`로 예산도 확인합니다. 기본 폴더를 교체하려면 먼저 기존 폴더를 별도 보관한 뒤 복구 파일을 복사하세요.

초기화는 `DataStore.__init__()`에서 없는 파일만 생성합니다. 거래·예산·반복 규칙 파일은 비어 있고 카테고리 파일에는 기본 이름이 들어갑니다. 기존 파일이 손상되었을 때 자동으로 덮어쓰지 않으므로 백업에서 복구하세요.

## 대용량 처리와 측정

`iter_transactions()`는 한 줄씩 읽고 `search()`는 조건에 맞는 거래를 반환합니다. 날짜 내림차순을 이용해 시작일보다 오래된 거래를 만나면 검색을 멈춥니다. 색인이 없어 전체 기간 검색과 ID 조회는 최대 전체 파일을 읽습니다. 저장도 기존 파일을 다시 쓰며 CSV 가져오기는 새 거래를 메모리에 모아 정렬합니다.

    py -m tools.benchmark -count 100000

Windows에서 임시 거래 10만 건으로 측정한 예시입니다. tracemalloc을 사용한 측정이며 시간과 메모리는 환경에 따라 달라집니다.

    스트리밍 검색: 결과 100건, 1.74초, 최대 0.17 MiB
    전체 목록 적재 후 검색: 결과 100건, 1.91초, 최대 44.58 MiB

거래가 더 많아지면 날짜와 ID 색인이 있는 SQLite 저장소를 검토할 수 있습니다. 현재 구현에는 색인이 없으며, JSONL을 유지한다면 날짜별 파일 분할이나 별도 색인 갱신 비용도 고려해야 합니다.

## 보완 테스트

    py -m unittest discover -s tests -v

`tests/test_import_and_errors.py`에서 중복 헤더, 잘못된 행, 깨진 CSV의 기존 파일 유지, 종료 코드를 확인합니다. 테스트와 성능 도구는 임시 폴더를 사용합니다.

## 참고 저장소 비교와 추가 기능

[참고 저장소](https://github.com/jongkyubae92/Budget-App)의 명령과 모듈 구성을 비교했습니다. 기존 거래 관리, CSV, 백업, 반복 거래는 이미 지원합니다. 아래 기능을 기존 구조에 맞춰 추가했습니다.

| 기능 | 사용 방법 | 구현 위치 |
| --- | --- | --- |
| 입력 재시도 | `add`에서 잘못된 날짜·타입·카테고리·금액을 다시 입력 | `cli.py`의 `ask_valid()` |
| 검색 건수 제한 | `search -category food -limit 5` | `cli.py`의 검색 분기 |
| 예산 목록 | `budget list` 또는 `budget show` | `cli.py`의 예산 명령 |
| 실행 시간 | `summary -month 2026-12 -time` | `decorators.py`의 `timed()` |
| 실행 로그 | 명령 종료 후 저장 폴더의 `app.log`에 시각, 명령, 종료 코드 기록 | `decorators.py`의 `log_execution()` |

    py -m budget_app search -category food -limit 5
    py -m budget_app budget list
    py -m budget_app summary -month 2026-12 -time

로그에는 거래 금액과 메모를 기록하지 않습니다. 로그 쓰기가 실패하면 경고를 표시하며 명령 결과는 유지합니다.

## 실행 화면

![자동 테스트 결과](img/01-tests.jpg)

![명령 실행 결과](img/02-commands.jpg)

Windows에서 다음 명령으로 검증 결과 창을 다시 열 수 있습니다.

    py -m tools.test_report

# Week 02 선수 과정: Python Practice

> Advanced Python을 시작하기 전에 데이터 처리에 필요한 Python 문법을 작은 문제로 익히는 과정입니다. 모든 실습은 Python 표준 라이브러리만 사용하며 독립적으로 실행할 수 있습니다.
>
> **실습 파일 구성 안내**
> - **`.py` 파일 (전체 코드 실행용):** 터미널에서 스크립트 전체를 한 번에 실행해 최종 결과를 확인합니다.
> - **`.ipynb` 파일 (단계별 학습용 Jupyter Notebook):** 동일한 주제를 데이터 준비 → 핵심 로직 → 중간 결과 관찰 → 연습 과제 순으로 셀 단위로 실행하며 학습합니다. VS Code/Cursor의 Jupyter 확장 또는 `jupyter lab`으로 열 수 있습니다.

## 학습 목표

이 과정을 끝내면 다음 코드를 읽고 직접 작성할 수 있어야 합니다.

- 변수, 문자열, 숫자, 리스트, 딕셔너리로 데이터를 표현한다.
- `if`, `for`, 함수로 레코드를 반복 처리한다.
- 리스트 컴프리헨션과 `yield`의 차이를 설명한다.
- `try/except/finally`와 `with`로 오류와 파일을 다룬다.
- 함수를 모듈처럼 분리하고 `if __name__ == "__main__"`의 의미를 설명한다.
- 클래스의 속성과 메서드로 데이터와 동작을 묶는다.
- 리스트를 정렬하고 슬라이싱하여 필요한 범위의 데이터를 선택한다.
- 키를 기준으로 레코드를 그룹화하고 그룹별로 집계한다.

## 시작 순서

단계별 학습은 각 주제의 `.ipynb` 노트북을 셀 단위로 실행하고, 전체 코드 한 번에 실행은 아래 `.py` 명령어로 확인하세요.

```bash
# 전체 코드 실행 (.py)
python level-00-python-practice/01_values_control_flow.py
python level-00-python-practice/02_functions_collections.py
python level-00-python-practice/03_comprehensions_iterators.py
python level-00-python-practice/04_exceptions_files.py
python level-00-python-practice/05_modules_entrypoint.py
python level-00-python-practice/06_classes_objects.py
python level-00-python-practice/07_sorting_slicing.py
python level-00-python-practice/08_grouping_aggregation.py
```

## 실습 목록

### 01. 값, 조건문, 반복문

파일: [01_values_control_flow.py](./01_values_control_flow.py) (전체 실행) | [01_values_control_flow.ipynb](./01_values_control_flow.ipynb) (단계별 학습)

거래 레코드는 딕셔너리 하나로 표현하고, 여러 거래는 리스트에 담습니다. `for`로 모든 레코드를 순회하고 `if`로 `SUCCESS` 상태만 골라 금액을 합산합니다.

```python
transaction = {"amount": 12000, "status": "SUCCESS"}
if transaction["status"] == "SUCCESS":
    print(transaction["amount"])
```

이 구조는 Advanced Python의 성공 이벤트 필터링, CSV 행 처리, 파이프라인 변환의 출발점입니다.

### 02. 함수와 컬렉션

파일: [02_functions_collections.py](./02_functions_collections.py) (전체 실행) | [02_functions_collections.ipynb](./02_functions_collections.ipynb) (단계별 학습)

함수는 입력을 받아 한 가지 변환을 수행하고 결과를 반환합니다. 리스트는 순서가 있는 여러 값, 딕셔너리는 이름으로 찾는 값을 표현합니다. 실습에서는 원시 거래를 정규화한 뒤 `tx_id`를 키로 조회합니다.

```python
def normalize(amount: str) -> float:
    return float(amount)

print(normalize("1200.5"))
```

함수로 변환 규칙을 분리하면 같은 규칙을 여러 데이터에 재사용할 수 있습니다. 이후 `dataclass`와 Pydantic 모델을 사용할 때도 입력과 출력의 경계를 이해하는 데 도움이 됩니다.

### 03. 컴프리헨션과 이터레이터

파일: [03_comprehensions_iterators.py](./03_comprehensions_iterators.py) (전체 실행) | [03_comprehensions_iterators.ipynb](./03_comprehensions_iterators.ipynb) (단계별 학습)

리스트 컴프리헨션은 기존 컬렉션에서 조건에 맞는 새 리스트를 간결하게 만드는 표현입니다. 제너레이터 함수는 `yield`를 사용해 값을 한 번에 하나씩 만듭니다.

```python
numbers = [1, 2, 3, 4]
even_numbers = [number for number in numbers if number % 2 == 0]
```

리스트는 결과 전체를 즉시 만들고, 제너레이터는 `next()`를 호출할 때 다음 값을 만듭니다. 이 차이가 Advanced Python의 대용량 스트리밍과 OOM 방지로 이어집니다.

### 04. 예외 처리와 파일

파일: [04_exceptions_files.py](./04_exceptions_files.py) (전체 실행) | [04_exceptions_files.ipynb](./04_exceptions_files.ipynb) (단계별 학습)

외부 파일에는 숫자가 아닌 값, 빈 줄, 예상하지 못한 형식이 들어올 수 있습니다. `try/except`로 한 행의 실패를 처리하고, `with`로 파일을 열어 자동으로 닫습니다. `finally`는 성공 또는 실패와 관계없이 임시 파일을 정리할 때 사용합니다.

```python
try:
    value = float(text)
except ValueError:
    print("잘못된 숫자")
```

이 구조는 대용량 CSV를 청크 단위로 읽거나 외부 API 오류를 재시도할 때 필요한 기본 도구입니다.

### 05. 모듈과 실행 진입점

파일: [05_modules_entrypoint.py](./05_modules_entrypoint.py) (전체 실행) | [05_modules_entrypoint.ipynb](./05_modules_entrypoint.ipynb) (단계별 학습)

함수를 파일로 분리하면 다른 코드에서 import해 재사용할 수 있습니다. 다음 조건문은 파일을 직접 실행할 때만 `main()`을 실행하고, import될 때는 실행하지 않습니다.

```python
if __name__ == "__main__":
    main()
```

실행 가능한 스크립트와 테스트에서 import하는 함수가 서로 방해하지 않게 만드는 기본 패턴입니다. Advanced Python의 모든 독립 실행 스크립트가 이 패턴을 사용합니다.

### 06. 클래스와 객체

파일: [06_classes_objects.py](./06_classes_objects.py) (전체 실행) | [06_classes_objects.ipynb](./06_classes_objects.ipynb) (단계별 학습)

클래스는 데이터인 속성과 그 데이터를 처리하는 메서드를 하나의 단위로 묶습니다. `Transaction` 객체는 자신의 `amount`를 할인하고 요약할 수 있습니다.

```python
transaction = Transaction("TX-01", 10000)
transaction.apply_discount(0.1)
print(transaction.summary())
```

`self`는 메서드를 호출한 객체를 가리킵니다. 다음 단계에서는 이 개념 위에 `dataclass`, 인스턴스 메서드, `classmethod`, 추상 클래스와 의존성 주입을 쌓습니다.

### 07. 정렬, 슬라이싱, 배열 처리

파일: [07_sorting_slicing.py](./07_sorting_slicing.py) (전체 실행) | [07_sorting_slicing.ipynb](./07_sorting_slicing.ipynb) (단계별 학습)

Python의 리스트는 여러 레코드를 순서대로 담고, 인덱스와 슬라이스로 일부를 선택할 수 있습니다. `sorted()`는 원본 리스트를 바꾸지 않고 정렬된 새 리스트를 반환합니다. `key`에는 각 항목에서 비교에 사용할 값을 꺼내는 함수를 전달합니다.

```python
transactions = [
    {"tx_id": "TX-01", "amount": 1200},
    {"tx_id": "TX-02", "amount": 800},
]

ordered = sorted(transactions, key=lambda item: item["amount"])
print(ordered[0]["tx_id"])  # TX-02
```

`lambda item: item["amount"]`는 각 거래에서 정렬 기준인 `amount`만 꺼내는 한 줄짜리 함수입니다. `lambda`를 일반 함수로 풀어 쓰면 다음과 같습니다.

```python
def get_amount(item):
    return item["amount"]

ordered = sorted(transactions, key=get_amount)
```

따라서 위 코드는 “거래 전체를 비교하라”가 아니라 “각 거래의 금액을 비교해서 거래 전체의 순서를 바꾸라”는 뜻입니다. `reverse=True`를 추가하면 큰 금액부터 정렬합니다.

```python
ordered = sorted(
    transactions,
    key=lambda item: item["amount"],
    reverse=True,
)
```

`lambda`는 정렬뿐 아니라 `filter()`와 `map()`에도 자주 사용됩니다. 세 함수의 역할은 다음과 같이 구분할 수 있습니다.

```text
sorted  : 여러 항목의 순서를 바꾼다
filter  : 조건에 맞는 항목만 남긴다
map     : 모든 항목을 다른 값으로 변환한다
```

`filter()`는 조건 함수가 `True`를 반환한 거래만 남깁니다.

```python
transactions = [
    {"tx_id": "TX-01", "amount": 1200, "status": "SUCCESS"},
    {"tx_id": "TX-02", "amount": 800, "status": "FAILED"},
]

successful = filter(
    lambda item: item["status"] == "SUCCESS",
    transactions,
)
print(list(successful))
# [{'tx_id': 'TX-01', 'amount': 1200, 'status': 'SUCCESS'}]
```

`map()`은 모든 거래에 함수를 적용해 새로운 값을 만듭니다.

```python
amounts_with_tax = map(
    lambda item: item["amount"] * 1.1,
    transactions,
)
print(list(amounts_with_tax))
# [1320.0, 880.0]
```

`filter()`와 `map()`은 즉시 리스트를 반환하지 않고 iterator를 반환합니다. 그래서 결과를 여러 번 사용하거나 화면에 표시할 때는 `list()`로 변환합니다. 한 번 `list()`로 소비한 iterator는 다시 순회할 수 없습니다. 같은 작업은 리스트 컴프리헨션으로도 표현할 수 있습니다.

```python
successful = [
    item for item in transactions
    if item["status"] == "SUCCESS"
]
amounts_with_tax = [item["amount"] * 1.1 for item in transactions]
```

작은 변환은 컴프리헨션이 읽기 쉬울 수 있고, 여러 단계의 대용량 처리는 `filter()`, `map()`, 제너레이터를 연결해 필요한 시점에 처리할 수 있습니다.

슬라이싱은 `list[start:stop:step]` 형식이며 `stop` 위치는 포함하지 않습니다.

```python
values = [10, 20, 30, 40, 50]
values[:2]   # [10, 20]       처음 두 개
values[1:4]  # [20, 30, 40]   인덱스 1부터 3까지
values[:-1]  # [10, 20, 30, 40] 마지막 하나를 제외한 전체
values[-1:]  # [50]           마지막 하나를 리스트로 유지
values[::2]  # [10, 30, 50]   두 칸마다 선택
```

`values[-1]`은 값 하나를 반환하지만 `values[-1:]`은 리스트를 반환합니다. `[:-1]`은 “마지막 값을 삭제”하는 것이 아니라 마지막 값 전까지를 복사한 새 리스트를 만든다는 점도 기억하세요.

### 08. 그룹화와 집계

파일: [08_grouping_aggregation.py](./08_grouping_aggregation.py) (전체 실행) | [08_grouping_aggregation.ipynb](./08_grouping_aggregation.ipynb) (단계별 학습)

데이터 엔지니어링에서는 “카테고리별 매출 합계”처럼 같은 키를 가진 레코드를 묶은 뒤 개수, 합계, 평균을 계산하는 일이 많습니다. `defaultdict(list)`는 키가 처음 등장했을 때 빈 리스트를 자동으로 만들어 그룹화하기 편리합니다.

```python
from collections import defaultdict

grouped = defaultdict(list)
for transaction in transactions:
    grouped[transaction["category"]].append(transaction)

totals = {
    category: sum(item["amount"] for item in items)
    for category, items in grouped.items()
}
```

`itertools.groupby()`도 그룹화에 사용할 수 있지만 SQL의 `GROUP BY`처럼 전체 데이터를 자동으로 찾아 묶지는 않습니다. 같은 키가 연속되어 있어야 하므로 사용 전에 키 기준으로 `sorted()`해야 합니다.

```python
from itertools import groupby

ordered = sorted(transactions, key=lambda item: item["category"])
for category, items in groupby(ordered, key=lambda item: item["category"]):
    print(category, list(items))
```

`groupby()`가 반환하는 `items`는 한 번만 소비할 수 있는 이터레이터입니다. 나중에 다시 사용해야 한다면 실습처럼 `list(items)`로 저장하세요.

## 다음 단계 연결

| 선수 과정 | Advanced Python에서 이어지는 개념 |
|---|---|
| 값·조건·반복 | 이벤트 필터링, CSV 행 처리 |
| 함수·컬렉션 | 데이터 변환 함수, 파이프라인 단계 |
| 컴프리헨션·이터레이터 | 제너레이터 체이닝과 지연 평가 |
| 예외·파일 | 청크 처리, 재시도, 구조화된 오류 로그 |
| 모듈·진입점 | 독립 실행 스크립트와 테스트 가능한 코드 |
| 클래스·객체 | dataclass, Pydantic 모델, ABC, 컨텍스트 매니저 |
| 정렬·슬라이싱 | 정렬된 입력, 레코드 범위 선택, 배치 데이터 처리 |
| 그룹화·집계 | 카테고리별 집계, `groupby()`와 이터레이터 |

선수 과정을 마쳤다면 [Advanced Python](../README.md)으로 이동하세요.

## 연습 과제

1. `01_values_control_flow.py`에 `CANCELLED` 거래를 제외하는 조건을 추가하세요.
2. `02_functions_collections.py`에 통화가 없을 때 `KRW`를 반환하는 함수를 추가하세요.
3. `03_comprehensions_iterators.py`의 제너레이터에 `amount >= 200` 조건을 추가하세요.
4. `04_exceptions_files.py`에서 빈 줄을 별도 메시지 없이 건너뛰세요.
5. `05_modules_entrypoint.py`에 빈 리스트 평균과 음수 금액 처리를 위한 함수를 추가하세요.
6. `06_classes_objects.py`에 `currency` 속성과 통화가 포함된 `summary()`를 추가하세요.
7. `07_sorting_slicing.py`에서 금액이 가장 큰 거래 2개만 선택하세요.
8. `08_grouping_aggregation.py`에 카테고리별 거래 건수와 평균 금액을 추가로 계산하세요.

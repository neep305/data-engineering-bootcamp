# 📂 Week 14: PySpark DataFrame API & 윈도우 분석 함수 (DataFrame & Windows)

> **💡 학습 가이드**  
> 분산 데이터 엔지니어링의 표준 인터페이스인 **PySpark DataFrame API**, 정밀한 분석을 위한 **Window Functions**, **Complex Data Types (Array/Struct/Map)** 및 **Apache Arrow 기반 Pandas Vectorized UDF**를 학습합니다.  
> 본 가이드는 **명시적 StructType 스키마 선언(Level 1)**부터 **Rank/Lag/누적합 윈도우 함수(Level 2)**, **중첩 구조체 분해 및 Explode(Level 3)**, **Vectorized Pandas UDF 고속 연산(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨에는 실제 동작하는 독립 실행형 파이썬 스크립트 및 통합 검증 러너가 제공됩니다.**

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: DataFrame 기초 & 명시적 스키마 (DataFrame Basics)]
  ├─ 01_spark_session_schema.py      👉 StructType / StructField 명시적 스키마 선언
  ├─ 02_dataframe_transformations.py 👉 withColumn, when/otherwise 및 filter 변환
  └─ 03_dataframe_runner.py          👉 Level 1 통합 실행 러너

[Level 2: 윈도우 함수 & 복합 집계 (Window Functions)]
  ├─ 01_window_lead_lag_rank.py      👉 PartitionBy & OrderBy 기반 순위(Rank) 및 전일 대비 증감(Lag)
  ├─ 02_running_cumulative_aggregates.py 👉 rowsBetween 기반 일자별 누적 매출(Running Total)
  └─ 03_window_runner.py             👉 Level 2 통합 실행 러너

[Level 3: 복합 데이터 타입 & 배열 평탄화 (Complex Types & Explode)]
  ├─ 01_nested_json_struct_array.py  👉 중첩 JSON StructField 및 array_contains
  ├─ 02_explode_flatten_analytics.py 👉 explode() 함수를 활용한 1:N 품목 배열 평탄화
  └─ 03_complex_types_runner.py      👉 Level 3 통합 실행 러너

[Level 4: 고성능 벡터화 UDF (Vectorized Pandas UDF)]
  ├─ 01_standard_udf_bottleneck.py   👉 Row-by-Row Python UDF의 직렬화 IPC 병목 분석
  ├─ 02_pandas_vectorized_udf.py     👉 Apache Arrow Zero-Copy 기반 @pandas_udf 고속 연산
  └─ 03_udf_benchmark_runner.py      👉 Week 14 전체 실습 마스터 검증 러너
```

---

## 🟢 Level 1: DataFrame 기초 & 명시적 스키마
* 📄 [01_spark_session_schema.py](./level-01-dataframe-basics/01_spark_session_schema.py)
* 📄 [02_dataframe_transformations.py](./level-01-dataframe-basics/02_dataframe_transformations.py)
* 🚀 **실행 러너:** `python level-01-dataframe-basics/03_dataframe_runner.py`

---

## 🟡 Level 2: 윈도우 함수 & 복합 집계
* 📄 [01_window_lead_lag_rank.py](./level-02-window-functions/01_window_lead_lag_rank.py)
* 📄 [02_running_cumulative_aggregates.py](./level-02-window-functions/02_running_cumulative_aggregates.py)
* 🚀 **실행 러너:** `python level-02-window-functions/03_window_runner.py`

---

## 🟠 Level 3: 복합 데이터 타입 & 배열 평탄화
* 📄 [01_nested_json_struct_array.py](./level-03-complex-types/01_nested_json_struct_array.py)
* 📄 [02_explode_flatten_analytics.py](./level-03-complex-types/02_explode_flatten_analytics.py)
* 🚀 **실행 러너:** `python level-03-complex-types/03_complex_types_runner.py`

---

## 🔴 Level 4: 고성능 벡터화 UDF
* 📄 [01_standard_udf_bottleneck.py](./level-04-vectorized-udf/01_standard_udf_bottleneck.py)
* 📄 [02_pandas_vectorized_udf.py](./level-04-vectorized-udf/02_pandas_vectorized_udf.py)
* 📄 [03_udf_benchmark_runner.py](./level-04-vectorized-udf/03_udf_benchmark_runner.py)
* 🚀 **통합 실행:** `python level-04-vectorized-udf/03_udf_benchmark_runner.py`

---

## ⚙️ 실행 환경 설정

> 본 주차의 모든 스크립트는 **실제 PySpark**를 `SparkSession.builder.master("local[*]")`로 구동합니다. (Docker/클러스터 불필요)
> Level 4의 `@pandas_udf`는 Apache Arrow 직렬화를 사용하므로 `pandas`/`pyarrow`가 필요합니다.

```bash
# 1) Java 설치 확인 (Spark 3.5.x는 Java 8/11/17 지원)
java -version

# 2) 의존성 설치 (pyspark + pandas + pyarrow)
pip install -r requirements.txt

# 3) 실행 예시
python level-02-window-functions/03_window_runner.py
python level-04-vectorized-udf/03_udf_benchmark_runner.py   # Week 14 전체 검증
```

- 모든 스크립트에는 `assert` 기반 자가 검증이 포함되어, 학습자가 코드를 수정하다 오류를 내면 즉시 감지됩니다.

---

## 🛠️ 실습 과제

1. **[Level 1 과제]** [02_dataframe_transformations.py](./level-01-dataframe-basics/02_dataframe_transformations.py)에 국가별 부가세(`tax_rate`: KR=0.1, US=0.08)를 반영한 최종 결제액(`final_amount`) 컬럼을 추가하세요.
2. **[Level 2 과제]** [02_running_cumulative_aggregates.py](./level-02-window-functions/02_running_cumulative_aggregates.py)에서 최근 7일 간의 이동합계(Moving Sum)를 계산하는 Window 프레임을 구성하세요.
3. **[Level 3 과제]** [02_explode_flatten_analytics.py](./level-03-complex-types/02_explode_flatten_analytics.py)에서 배열의 인덱스 번호까지 함께 추출하는 `posexplode()` 연산을 구현하세요.
4. **[Level 4 과제]** 일반 Python UDF와 Pandas Vectorized UDF의 성능 차이가 발생하는 이유를 Apache Arrow 메모리 레이아웃 관점에서 서술하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: PySpark에서 일반 Python UDF 사용을 지양하고 Built-in 함수나 Pandas UDF를 권장하는 이유는?**
  * **A:** 일반 Python UDF는 JVM과 Python 워커 프로세스 간에 매 행(Row)마다 데이터를 직렬화/역직렬화(Pickle)하여 소켓 IPC로 주고받아야 하므로 막대한 I/O 병목이 발생합니다. 또한 Spark의 Catalyst 최적화 엔진이 파이썬 코드를 블랙박스로 취급하여 최적화가 불가능해집니다. 반면 **PySpark 내장 함수(Built-in)**는 JVM 내부에서 바로 실행되며, 불가피한 파이썬 사용자 정의 로직은 **Apache Arrow의 Zero-Copy 메모리 공유를 활용하는 Pandas UDF(@pandas_udf)**를 사용해야 10배 이상의 고속 처리가 가능합니다.

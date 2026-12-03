# 📂 Week 16: [Month 4 종합 미션] 대규모 분산 데이터 처리 파이프라인 (Big Data Batch Processing)

> **💡 학습 가이드**  
> 4개월 차(Spark RDD/DataFrame 아키텍처, Window Functions, 셔플 최적화, 스큐 해결 및 AQE)의 모든 분산 컴퓨팅 기술을 집대성하여, **테라바이트급 데이터를 안전하고 빠르게 처리하는 엔터프라이즈 Spark 배치 파이프라인**을 완성합니다.  
> 본 가이드는 **대용량 파티션 분산 수집(Level 1)**부터 **Broadcast 차원 조인 & RFM 마트 변환(Level 2)**, **분산 데이터 품질 검증(Level 3)**, **Spark Cluster E2E 통합 프로젝트(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨에는 실제 동작하는 독립 실행형 파이썬 스크립트 및 통합 검증 러너가 제공됩니다.**

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: 분산 수집 & 스키마 매핑 (Distributed Ingestion)]
  ├─ 01_distributed_raw_ingest.py    👉 분산 데이터 파티션 청크 수집 및 병렬 I/O
  ├─ 02_schema_mapper.py             👉 분산 스키마 파싱 및 통화 환율 정규화
  └─ run.py                          👉 Level 1 통합 실행 러너

[Level 2: 분산 마트 & RFM 분석 (Distributed Mart & Analytics)]
  ├─ 01_skew_resilient_mart_transform.py 👉 Broadcast Join 기반 셔플 프리 세그먼트 집계
  ├─ 02_spark_sql_analytics.py       👉 Spark SQL을 활용한 RFM 고객 등급 분류
  └─ run.py                          👉 Level 2 통합 실행 러너

[Level 3: 분산 품질 검증 & 리포팅 (Quality Suite & Reporting)]
  ├─ 01_distributed_quality_suite.py 👉 PyDeequ 스타일 Completeness & Non-negative 검증
  ├─ 02_anomaly_reporter.py          👉 배치 실행 품질 감사 JSON 리포트 생성기
  └─ run.py                          👉 Level 3 통합 실행 러너

[Level 4: Month 4 종합 Spark 프로젝트 (Production E2E)]
  ├─ scripts/spark_batch_engine.py   👉 Ingest + Broadcast Join + RFM + DQ 엔진
  ├─ docker-compose.yml              👉 Spark Master & Worker 클러스터 스택
  └─ run_e2e_spark_mission.sh        👉 원클릭 종합 미션 검증 스크립트
```

---

## 🟢 Level 1: 분산 수집 & 스키마 매핑
* 📄 [01_distributed_raw_ingest.py](./level-01-distributed-ingest/01_distributed_raw_ingest.py)
* 📄 [02_schema_mapper.py](./level-01-distributed-ingest/02_schema_mapper.py)
* 🚀 **실행 러너:** `python level-01-distributed-ingest/run.py`

---

## 🟡 Level 2: 분산 마트 & RFM 분석
* 📄 [01_skew_resilient_mart_transform.py](./level-02-skew-resilient-mart/01_skew_resilient_mart_transform.py)
* 📄 [02_spark_sql_analytics.py](./level-02-skew-resilient-mart/02_spark_sql_analytics.py)
* 🚀 **실행 러너:** `python level-02-skew-resilient-mart/run.py`

---

## 🟠 Level 3: 분산 품질 검증 & 리포팅
* 📄 [01_distributed_quality_suite.py](./level-03-distributed-quality/01_distributed_quality_suite.py)
* 📄 [02_anomaly_reporter.py](./level-03-distributed-quality/02_anomaly_reporter.py)
* 🚀 **실행 러너:** `python level-03-distributed-quality/run.py`

---

## 🔴 Level 4: Month 4 종합 Spark 프로젝트
* 📁 [level-04-production-e2e](./level-04-production-e2e)
* 🚀 **실행 스크립트:** `bash level-04-production-e2e/run_e2e_spark_mission.sh`

---

## ⚙️ 실행 환경 설정

> 본 미션의 **기본(default) 경로는 실제 PySpark를 `SparkSession.builder.master("local[*]")`로 구동**하며 Docker/클러스터가 전혀 필요 없습니다.

```bash
# 1) Java 설치 확인 (Spark 3.5.x는 Java 8/11/17 지원)
java -version

# 2) 의존성 설치
pip install -r requirements.txt

# 3) 레벨별 실행
python level-01-distributed-ingest/run.py
python level-02-skew-resilient-mart/run.py
python level-03-distributed-quality/run.py

# 4) Level 4 종합 미션 (Ingest → Broadcast Join → RFM Mart → DQ Gate)
bash level-04-production-e2e/run_e2e_spark_mission.sh
```

- 각 단계에는 `assert` 기반 데이터 품질/실행 검증이 포함되어, 파이프라인이 조용히 깨지지 않고 즉시 실패합니다.

### (선택) 실제 스탠드얼론 클러스터에 연결하기 — 고급
기본 실습은 `local[*]`로 충분하지만, 실제 마스터/워커 분산 실행을 체험하려면 `level-04-production-e2e/docker-compose.yml`(bitnami/spark)로 클러스터를 띄운 뒤 엔진의 마스터를 `spark://localhost:7077`로 바꿔 제출할 수 있습니다.

```bash
docker compose -f level-04-production-e2e/docker-compose.yml up -d   # Spark master+worker
# SparkSession.builder.master("spark://localhost:7077") 로 변경하여 제출
```

---

## 🛠️ 실습 과제

1. **[Level 1 과제]** [01_distributed_raw_ingest.py](./level-01-distributed-ingest/01_distributed_raw_ingest.py)에서 생성할 파티션 수를 8개로 늘리고 병렬 청크 생성을 테스트하세요.
2. **[Level 2 과제]** [02_spark_sql_analytics.py](./level-02-skew-resilient-mart/02_spark_sql_analytics.py)에 고객의 첫 구매일과 마지막 구매일 간의 유지 일수(`DATEDIFF(last_order, first_order) AS retention_days`)를 추가하세요.
3. **[Level 3 과제]** [01_distributed_quality_suite.py](./level-03-distributed-quality/01_distributed_quality_suite.py)에 주문 ID의 중복 여부를 검사하는 `Uniqueness` Assertion을 추가하세요.
4. **[Level 4 종합 미션]** [run_e2e_spark_mission.sh](./level-04-production-e2e/run_e2e_spark_mission.sh)를 실행하여 Spark 분산 엔진이 정상 통과하는지 검증하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: Spark 기반 대용량 배치 파이프라인에서 드라이버(Driver)와 익스큐터(Executor)의 역할 분담 모범 원칙은?**
  * **A:** **드라이버(Driver)**는 Job의 계획 수립(Catalyst 최적화), DAG 생성, 익스큐터 작업 할당(Task Scheduling) 및 메타데이터 관리만 전담해야 하며, **절대 실제 데이터셋 자체를 드라이버 메모리로 로드(`df.collect()`, `toPandas()`)해서는 안 됩니다.** 모든 대용량 연산, 필터링, 정렬, 저장은 **익스큐터(Executor) 노드들에 균등하게 분산 병렬 위임**하고 결과는 분산 파일 시스템(S3, HDFS)에 직접 파티셔닝 저장해야 클러스터 안정성이 유지됩니다.

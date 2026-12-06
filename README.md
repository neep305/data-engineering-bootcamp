# Data Engineering Bootcamp

Python과 SQL부터 Airflow, dbt, Spark, Kafka, Lakehouse, DataOps까지 단계적으로 학습하는 실전형 데이터 엔지니어링 커리큘럼입니다.

기본 과정은 24주(6개월)이며, 클라우드 배치 파이프라인(Week 25)과 데이터 품질·계약(Week 26)을 다루는 심화 트랙이 추가되어 있습니다. 각 주차는 개념 학습, 단계별 실습, 종합 미션, 기술 면접 주제로 구성됩니다.

## 학습 목표

- 신뢰할 수 있고 재실행 가능한 데이터 파이프라인 설계
- 배치와 스트리밍 데이터 처리 기술 습득
- 데이터 모델링, 품질 관리, 거버넌스 실무 적용
- 클라우드 데이터 플랫폼과 DataOps 운영 경험 확보
- 포트폴리오로 활용할 수 있는 End-to-End 프로젝트 완성

## 커리큘럼

| 과정 | 기간 | 핵심 주제 |
| --- | --- | --- |
| Month 1 | Week 01-04 | SQL, Python, Linux, Git, Docker |
| Month 2 | Week 05-08 | 차원 모델링, Airflow, 배치 파이프라인 |
| Month 3 | Week 09-12 | AWS, Cloud DW, dbt, Cloud ELT |
| Month 4 | Week 13-16 | Spark, PySpark, 분산 처리, 성능 최적화 |
| Month 5 | Week 17-20 | Kafka, Structured Streaming, 실시간 파이프라인 |
| Month 6 | Week 21-24 | Lakehouse, 거버넌스, DataOps, 캡스톤 |
| 심화 트랙 | Week 25 | Historical 및 Incremental 클라우드 배치 파이프라인 |
| 심화 트랙 | Week 26 | 데이터 품질, pandera, dbt 계약, 격리·알림 |

주차별 학습 순서와 바로가기는 [전체 로드맵](./ROADMAP.md)에서 확인할 수 있습니다. 사전 준비물, 주당 학습 시간 배분, 취업 준비 병행 트랙, 진행 체크리스트도 `ROADMAP.md`에 함께 정리되어 있습니다.

## 학습 방법

1. `ROADMAP.md`의 [사전 준비물](./ROADMAP.md#사전-준비물)을 먼저 준비합니다.
2. `ROADMAP.md`에서 학습할 주차를 선택합니다.
3. 해당 주차의 `README.md`에서 개념과 실습 환경을 확인합니다.
4. Level 1부터 Level 4까지 순서대로 코드를 실행합니다.
5. 각 단계의 과제와 종합 미션을 직접 구현합니다. Month 1-2는 주차별 `exercises/check.py`로 내 풀이를 자동 채점하고, `exercises/solutions/`에서 정답과 해설을 확인할 수 있습니다.
6. 기술 면접 Q&A를 자신의 언어로 설명하며 학습 내용을 정리합니다.
7. `ROADMAP.md`의 [취업 준비 병행 트랙](./ROADMAP.md#취업-준비-병행-트랙)에 따라 해당 Month의 취업 준비 활동을 함께 진행합니다.

각 주차는 다음 난이도 흐름을 따릅니다.

| 단계 | 목적 |
| --- | --- |
| Level 1 | 핵심 개념과 기본 API 이해 |
| Level 2 | 실무 패턴 적용 |
| Level 3 | 신뢰성, 품질, 운영 요구사항 반영 |
| Level 4 | 프로덕션 수준의 종합 미션 수행 |

## 저장소 구조

```text
.
├── ROADMAP.md
├── tests/                  # 레포 자동 검증 (pytest, Month 1-2)
├── month-01-python-sql/
├── month-02-modeling-airflow/
├── month-03-cloud-dw-dbt/
├── month-04-spark-distributed-processing/
├── month-05-streaming-kafka/
├── month-06-end-to-end-dataops/
└── month-07-cloud-batch-pipeline/
```

레슨 러너와 과제 정답은 [`tests/`](./tests/README.md)의 pytest 스위트와 GitHub Actions(`curriculum-checks`)로 자동 검증합니다(Month 1-2, 클라우드 실계정이 필요한 Week 10 제외).

각 `month-*` 디렉터리에는 주차별 과정이 있으며, 각 주차의 `README.md`에 필요한 도구, 실행 명령, 실습 파일, 과제가 정리되어 있습니다. 실습마다 요구하는 기술이 다르므로 실행 전에 해당 주차의 안내를 먼저 확인하세요.

## 시작하기

처음 학습한다면 [Week 01 SQL 기초 선수 과정](./month-01-python-sql/week-01-advanced-sql/level-00-sql-basics/README.md)부터 시작해 [Week 01: 고급 SQL과 쿼리 최적화](./month-01-python-sql/week-01-advanced-sql/README.md)를 마친 후 [Week 02 Python Practice 선수 과정](./month-01-python-sql/week-02-advanced-python/level-00-python-practice/README.md)을 먼저 진행하세요. 이미 Python 기본기를 갖췄다면 [Week 02 Advanced Python](./month-01-python-sql/week-02-advanced-python/README.md)의 Level 1부터 시작할 수 있습니다. 전체 순서는 [로드맵](./ROADMAP.md)에서 확인하세요.
# 학습 로드맵

기본 과정은 Week 01부터 Week 24까지 순서대로 진행합니다. Week 25는 기본 과정 이후에 수행하는 심화 프로젝트이며, Week 26(데이터 품질)은 Week 12를 마친 뒤 언제든 진행할 수 있습니다.

목표는 **6개월 내에 데이터 엔지니어 취업/이직 인터뷰가 가능한 수준**에 도달하는 것입니다. 따라서 이 로드맵은 기술 학습 순서뿐 아니라, 사전 준비물, 주당 학습 시간, 취업 준비를 언제 병행해야 하는지까지 함께 관리합니다.

## 사전 준비물

Week 01을 시작하기 전에 아래 환경을 준비하세요. 매주 필요한 도구가 늘어나므로, 미리 계정을 만들어두면 클라우드/스트리밍 주차에서 대기 시간(승인, 결제 인증 등)으로 학습이 끊기지 않습니다.

| 구분 | 준비물 | 필요 시점 |
| --- | --- | --- |
| 로컬 환경 | Python 3.11+, Docker Desktop, Git, VS Code | Week 01 |
| 하드웨어 | 최소 16GB RAM 권장 (Spark, Kafka를 Docker로 동시에 띄우는 Month 4~6에는 8GB 이하 시 리소스 부족 가능) | Month 4 이전 |
| 클라우드 계정 | AWS 프리티어 계정 + 결제 알림(Billing Alarm) 설정, Snowflake/BigQuery 트라이얼 계정 | Week 09 |
| 비용 관리 | AWS Budgets로 월 한도 알림 설정, 실습 후 미사용 리소스(EC2, S3, Snowflake 웨어하우스) 즉시 정리 습관화 | Week 09 이후 상시 |
| 계정/프로필 | GitHub 계정 및 포트폴리오용 레포, LinkedIn 프로필 | Week 01 |

## 학습 방식 & 시간 배분

- **주당 학습 시간**: 주 15~20시간(평일 2시간 + 주말 5~6시간) 기준으로 설계되어 있습니다. 이보다 적게 투입 가능하다면 24주가 아닌 28~30주로 일정을 늘려 잡으세요. 무리한 압축보다 완주가 우선입니다.
- **주중/주말 배분 예시**: 평일에는 각 주차 README의 개념 정리와 Level 1~2 실습, 주말에는 Level 3~4(신뢰성/운영/종합 미션)와 기술 면접 Q&A 복습을 진행합니다.
- **버퍼**: 각 Month의 마지막 주(04, 08, 12, 16, 20, 24)는 종합 미션 주차이자 해당 달의 버퍼 주간입니다. 진도가 밀렸다면 새 진도를 나가지 말고 이 주에 따라잡으세요.
- **복습 주기**: 매주 금요일(또는 학습 마무리 시점) 15분을 투자해 지난 1~2주차의 "기술 면접 & 실무 Q&A" 섹션을 다시 읽고 자신의 말로 설명해보세요. 개념은 반복 노출 없이는 인터뷰에서 바로 휘발됩니다.

## Month 1: 기초 및 파이프라인 엔진

> 이 달이 끝나면: SQL로 복잡한 분석 쿼리를 최적화하고, Python으로 견고한 배치 스크립트를 작성하고, Docker로 재현 가능한 실행 환경을 만들 수 있습니다.

- [Week 01: 고급 SQL과 쿼리 최적화](./month-01-python-sql/week-01-advanced-sql/README.md)
- [Week 02: 데이터 엔지니어링을 위한 Python (선수 과정 + Advanced Python)](./month-01-python-sql/week-02-advanced-python/README.md)
- [Week 03: Linux, Bash, Git](./month-01-python-sql/week-03-linux-bash-git/README.md)
- [Week 04: Docker와 Month 1 미션](./month-01-python-sql/week-04-docker-month1-mission/README.md)

## Month 2: 데이터 모델링 및 배치 오케스트레이션

> 이 달이 끝나면: 차원 모델을 설계하고 SCD를 구현하며, Airflow로 프로덕션 수준의 배치 파이프라인을 오케스트레이션할 수 있습니다.

- [Week 05: 차원 모델링과 SCD](./month-02-modeling-airflow/week-05-dimensional-modeling-scd/README.md)
- [Week 06: Apache Airflow 핵심 개념](./month-02-modeling-airflow/week-06-airflow-core/README.md)
- [Week 07: Apache Airflow 프로덕션 패턴](./month-02-modeling-airflow/week-07-airflow-advanced/README.md)
- [Week 08: 배치 파이프라인과 Month 2 미션](./month-02-modeling-airflow/week-08-batch-pipeline-mission/README.md)

## Month 3: 클라우드 및 Modern Data Stack

> 이 달이 끝나면: AWS 스토리지/IAM, 클라우드 데이터 웨어하우스, dbt를 활용해 클라우드 네이티브 ELT 파이프라인을 구축할 수 있습니다.

- [Week 09: AWS S3와 IAM](./month-03-cloud-dw-dbt/week-09-aws-storage-iam/README.md)
- [Week 10: Snowflake와 BigQuery](./month-03-cloud-dw-dbt/week-10-cloud-data-warehouse/README.md)
- [Week 11: dbt](./month-03-cloud-dw-dbt/week-11-modern-data-stack-dbt/README.md)
- [Week 12: Cloud ELT와 Month 3 미션](./month-03-cloud-dw-dbt/week-12-cloud-elt-mission/README.md)

## Month 4: 대용량 분산 처리

> 이 달이 끝나면: Spark 내부 구조를 이해하고 PySpark로 대용량 데이터를 처리하며, 데이터 스큐/셔플 등 성능 이슈를 진단하고 튜닝할 수 있습니다.

- [Week 13: Spark 아키텍처와 RDD](./month-04-spark-distributed-processing/week-13-spark-architecture-rdd/README.md)
- [Week 14: PySpark DataFrame과 Window Functions](./month-04-spark-distributed-processing/week-14-pyspark-dataframe-window/README.md)
- [Week 15: Spark 성능 최적화](./month-04-spark-distributed-processing/week-15-spark-performance-tuning/README.md)
- [Week 16: Spark 배치 처리와 Month 4 미션](./month-04-spark-distributed-processing/week-16-spark-batch-mission/README.md)

## Month 5: 스트리밍 및 실시간 처리

> 이 달이 끝나면: Kafka 내부 구조를 이해하고, Python/Spark Structured Streaming으로 실시간 파이프라인을 설계·운영할 수 있습니다.

- [Week 17: Apache Kafka 내부 구조](./month-05-streaming-kafka/week-17-kafka-internals/README.md)
- [Week 18: Python 기반 Kafka 파이프라인](./month-05-streaming-kafka/week-18-kafka-python-pipelines/README.md)
- [Week 19: Spark Structured Streaming](./month-05-streaming-kafka/week-19-spark-structured-streaming/README.md)
- [Week 20: 실시간 파이프라인과 Month 5 미션](./month-05-streaming-kafka/week-20-streaming-pipeline-mission/README.md)

## Month 6: End-to-End 프로젝트 및 DataOps

> 이 달이 끝나면: 배치/스트리밍 하이브리드 아키텍처, Lakehouse 거버넌스, DataOps/CI/CD를 아우르는 캡스톤 프로젝트와 포트폴리오, 기술 면접 준비를 마칩니다.

- [Week 21: 하이브리드 파이프라인 아키텍처](./month-06-end-to-end-dataops/week-21-hybrid-architecture/README.md)
- [Week 22: Lakehouse 거버넌스](./month-06-end-to-end-dataops/week-22-lakehouse-governance/README.md)
- [Week 23: DataOps와 CI/CD](./month-06-end-to-end-dataops/week-23-dataops-cicd/README.md)
- [Week 24: 캡스톤 프로젝트와 기술 인터뷰](./month-06-end-to-end-dataops/week-24-capstone-project/README.md)

## 심화 트랙

- [Week 25: Historical 및 Incremental 클라우드 배치 파이프라인](./month-07-cloud-batch-pipeline/week-25-historical-incremental-pipeline/README.md)
- [Week 26: 데이터 품질과 데이터 계약](./month-08-data-quality/week-26-data-quality-contracts/README.md) — Week 12 이후 언제든 수행 가능 (Week 08 Level 3, Week 11~12 선수)

## 취업 준비 병행 트랙

기술 학습만으로는 인터뷰까지 이어지지 않습니다. 아래 활동을 각 Month와 병행하세요. 캡스톤이 끝나는 Month 6에 몰아서 시작하면 지원 타이밍을 놓치기 쉽습니다.

| 시기 | 병행 활동 |
| --- | --- |
| Month 1 | GitHub 프로필/포트폴리오 레포 구조 세팅. 주 2~3회 SQL/Python 코딩 문제(LeetCode, HackerRank 등)를 풀며 라이브 코딩 감각 유지. |
| Month 2 | 주차별 학습 내용을 기술 블로그(velog, Tistory, GitHub Pages 등)에 정리하며 글쓰기로 개념을 재확인. 이력서 초안 작성 시작. |
| Month 3 | 클라우드 프로젝트 결과물(대시보드, 쿼리 최적화 사례)을 GitHub README에 정리. LinkedIn 프로필 최적화 및 현직 데이터 엔지니어 네트워킹 시작. |
| Month 4 | 이력서 1차 완성 후 현직자/커뮤니티 피드백 받기. 목표 기업/직무 공고를 리서치하여 요구 스택과 커리큘럼의 갭 확인. |
| Month 5 | 주니어/인턴 포지션 지원 시작. 스터디 그룹 또는 캠프 동료와 주 1회 모의 기술 면접 진행. |
| Month 6 | 캡스톤 완성 및 포트폴리오 공개(README에 아키텍처, 트러블슈팅, 성과 수치 포함). 주 2회 이상 모의 면접(기술+행동 면접) 및 지원 본격화. |

Week 24의 [PORTFOLIO_GUIDE.md](./month-06-end-to-end-dataops/week-24-capstone-project/level-04-production-e2e/PORTFOLIO_GUIDE.md)에 이력서 기재 템플릿, STAR 기반 트러블슈팅 문서화 템플릿, 최종 포트폴리오 체크리스트, 기술 면접 10제와 시스템 설계형 면접 질문이 정리되어 있습니다. Month 3부터 미리 훑어보고 어떤 성과 지표를 남겨야 할지 염두에 두고 실습하면 좋습니다.

## 진행 체크리스트

| Month | 완료 기준 | 완료 |
| --- | --- | --- |
| Month 1 | Week 01~04 미션 통과, GitHub 포트폴리오 레포 생성 | [ ] |
| Month 2 | Week 05~08 미션 통과, 이력서 초안 작성 | [ ] |
| Month 3 | Week 09~12 미션 통과, LinkedIn 프로필 정리 | [ ] |
| Month 4 | Week 13~16 미션 통과, 이력서 피드백 반영 완료 | [ ] |
| Month 5 | Week 17~20 미션 통과, 지원 시작 + 모의 면접 1회 이상 | [ ] |
| Month 6 | Week 21~24 캡스톤 및 포트폴리오 공개, 모의 면접 4회 이상 | [ ] |
| 심화 트랙 | Week 25 완료 | [ ] |
| 심화 트랙 | Week 26 완료 (Level 4 E2E 검증 통과) | [ ] |

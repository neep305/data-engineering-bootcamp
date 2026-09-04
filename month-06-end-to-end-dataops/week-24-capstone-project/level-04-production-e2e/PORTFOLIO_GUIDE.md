# 🏆 데이터 엔지니어 실전 이력서 포트폴리오 & 기술 인터뷰 10제 완벽 가이드

---

## 1. 💼 캡스톤 프로젝트 이력서(Resume) 기재 템플릿

```markdown
### [프로젝트] 엔터프라이즈 하이브리드 레이크하우스 & 실시간 스트리밍 데이터 플랫폼 구축
- **기간**: 2026.03 ~ 2026.08 (6개월)
- **기술 스택**: Apache Kafka (KRaft), Apache Spark, Delta Lake / Iceberg, Apache Airflow, dbt, PostgreSQL, Docker, Terraform, GitHub Actions
- **주요 역할 및 성과**:
  1. **실시간/배치 하이브리드 파이프라인 설계**: Kafka와 Spark Structured Streaming을 활용해 서브세컨드(<500ms) 지연시간의 실시간 이상 거래 필터링 시스템 구축.
  2. **메달리온 아키텍처(Medallion Lakehouse) 구현**: Bronze(원천 로그) ➔ Silver(정제 및 중복 제거) ➔ Gold(RFM 마트) 멀티홉 파이프라인 완성으로 쿼리 응답 시간 70% 단축.
  3. **DataOps 및 CI/CD 인프라 자동화**: Terraform 기반 클라우드 프로비저닝 및 GitHub Actions 파이프라인 단위 테스트/SQLFluff 린트 자동화 구축.
  4. **무중단 블루-그린(Blue-Green) 배포**: 뷰 스왑 기법으로 데이터 마트 배포 시 다운타임 0초 달성 및 1초 즉시 롤백 체계 완비.
```

---

## 2. 🎯 실전 기술 면접 질문 & 모범 답변 Top 10

### Q1. Kafka의 ISR(In-Sync Replicas)과 `min.insync.replicas`의 상관관계는?
> **A:** ISR은 파티션 Leader의 최신 커밋 로그를 뒤처짐 없이 따라붙고 있는 정상 복제본 집합입니다. `acks=all`과 `min.insync.replicas=2`를 함께 설정하면, 브로커 장애가 발생해도 Leader 외 최소 1개 이상의 Follower에 기록되어야 성공 ACK를 주므로 무유실(Zero Loss)이 보장됩니다.

### Q2. Spark에서 Data Skew가 발생했을 때 해결하는 Salting 기법의 원리는?
> **A:** 특정 키(예: 'VIP_USER')에 수천만 건의 데이터가 쏠려 단일 태스크가 지연될 때, 조인/집계 키 뒤에 `0~N` 사이의 임의 난수(Salt)를 붙여 N개의 분산 키로 쪼갠 뒤 1차 부분 집계를 수행하고, 이후 Salt를 제거하여 2차 최종 병합하는 기법입니다.

### Q3. Delta Lake / Iceberg의 타임 트래블(Time Travel) 동작 원리는?
> **A:** 스토리지 상의 Parquet 데이터 파일은 불변(Immutable)으로 유지되며, 메타데이터 JSON/Avro 커밋 로그에 버전별로 유효한 파일 목록이 스냅샷 형태로 기록됩니다. 따라서 특정 과거 버전(Version as of N)을 요청하면 해당 시점의 메타데이터 로그를 읽어 그 당시의 파일들만 스캔하므로 1초 만에 과거 시점을 완벽히 재현합니다.

### Q4. SCD Type 2를 증분 처리할 때 중복 및 시점 오차를 방지하는 방법은?
> **A:** `MERGE INTO` 문을 사용하여 변경 감지(`src.hash != tgt.hash`)된 기존 활성 레코드의 `is_current`를 `FALSE`, `end_date`를 어제로 닫고, 신규 변경 정보를 `is_current = TRUE`, `start_date = 오늘`로 새 행으로 INSERT하는 트랜잭션 쿼리를 단일 ACID 커밋으로 묶어 처리합니다.

### Q5. Spark Structured Streaming에서 Watermark가 필수적인 이유는?
> **A:** 실시간 윈도우 집계 시 과거 데이터가 유입될 수 있으므로 상태 저장소(State Store)에 데이터를 보관해야 하는데, 워터마크가 없다면 엔진이 과거 모든 시점의 상태를 무한정 메모리에 유지하여 OOM이 발생합니다. `withWatermark()`를 통해 허용 임계치를 넘긴 과거 윈도우 상태를 메모리에서 안전하게 정리(Purge)합니다.

### Q6. dbt의 Ephemeral, View, Table, Incremental 구체화(Materialization) 전략의 차이는?
> **A:** 
> - `ephemeral`: DB에 객체를 생성하지 않고 CTE(WITH 절)로 인라인 삽입
> - `view`: 단순 SQL 뷰로 생성 (스토리지 0, 쿼리 시 실시간 연산)
> - `table`: 물리 테이블로 매번 전체 재작성 (빠른 조회, 긴 빌드 시간)
> - `incremental`: `is_incremental()` 매크로로 변경된 증분 데이터만 `MERGE`

### Q7. Airflow에서 `catchup=False`의 의미와 Backfill 수동 실행 방법은?
> **A:** `catchup=False`는 DAG가 과거 `start_date`부터 현재까지 누락된 모든 스케줄 인터벌을 한꺼번에 실행(Backfill 폭풍)하는 것을 방지하고 가장 최근 인터벌만 실행합니다. 과거 데이터 재처리가 필요할 때는 CLI 명령어 `airflow dags backfill -s <start> -e <end> <dag_id>`를 사용하여 안전하게 제어합니다.

### Q8. DataOps에서 블루-그린 배포(Blue-Green Deployment)를 데이터 웨어하우스에 적용하는 방식은?
> **A:** 사용자가 바라보는 대상은 물리 테이블이 아니라 논리 뷰(`mart_sales_live`)입니다. 백그라운드에서 신규 비즈니스 로직을 적용한 그린 테이블(`mart_sales_v2`)을 격리 빌드하고 데이터 품질 검증이 통과하면, 뷰 정의를 그린 테이블로 즉시 원자적 교체(`CREATE OR REPLACE VIEW`)하여 쿼리 중단 0초 배포를 달성합니다.

### Q9. Repartition과 Coalesce의 내부 동작 차이와 최적화 가이드는?
> **A:** `repartition(N)`은 전체 클러스터 네트워크를 통해 데이터를 해시 재분배하는 Full Shuffle을 발생시키므로 파티션 수를 늘리거나 균등 분산할 때 사용합니다. `coalesce(N)`은 셔플 없이 인접 파티션을 메모리 상에서 병합하므로 필터링 후 파티션 수를 줄여 소형 파일(Small Files)을 방지할 때 훨씬 빠르고 효율적입니다.

### Q10. Spark Broadcast Hash Join (BHJ)의 장점과 적용 한계는?
> **A:** 소형 테이블(기본 10MB 이하)을 드라이버가 전체 익스큐터 메모리로 복제하여 대용량 팩트 테이블과의 조인 시 셔플(Shuffle Exchange) 비용을 0으로 만들어 10배 이상 빠릅니다. 단, 브로드캐스트 대상 테이블이 드라이버 메모리보다 크면 Driver OOM이 발생하므로 크기 관리에 유의해야 합니다.

---

## 3. 📖 STAR 기반 트러블슈팅 문서화 템플릿

이력서와 GitHub README에는 수치 없이 "파이프라인을 최적화했다"는 서술보다, STAR(Situation, Task, Action, Result) 형식으로 문제-조치-정량적 성과를 기록하는 것이 면접관에게 훨씬 설득력 있습니다.

```markdown
### 🛠️ Key Problem Solving & Performance Optimization

#### [사례 1] PySpark Data Skew 개선을 통한 배치 처리 시간 92% 단축
* **Situation (상황):** 일일 1억 건의 이커머스 클릭스트림 로그 집계 시 특정 인기 상품 및 비로그인 유저(`user_id=NULL`)의 이벤트가 집중되어 단일 Spark Task가 4시간 이상 지연되며 OOM(Spill to Disk 120GB) 발생.
* **Task (과제):** Shuffling Spill을 제거하고 SLA(30분 이내 완료)를 만족하도록 파이프라인 튜닝.
* **Action (조치):**
  - Spark UI의 Event Timeline을 분석하여 Skewed Task를 식별.
  - 편향된 키에 0~9 랜덤 Salt를 부여하는 Salting 기법 적용.
  - 카테고리 마스터 테이블을 Broadcast Join으로 전환하여 Shuffle 제거.
* **Result (결과):**
  - Shuffling Spill 120GB -> **0GB로 완전 제거**.
  - 전체 파이프라인 수행 시간 4시간 10분 -> **18분으로 92% 단축**.
  - 클라우드 컴퓨팅 비용 **65% 절감**.
```

캡스톤 프로젝트에서 실제로 겪은 트러블슈팅 사례 2~3개를 이 템플릿으로 정리해두면, "가장 어려웠던 문제는 무엇이었나요?" 유형의 질문에 수치 기반으로 답변할 수 있습니다.

---

## 4. 🏆 최종 포트폴리오 체크리스트

* [ ] **아키텍처 다이어그램:** 데이터 소스부터 BI/서빙단까지 명확한 흐름과 컴포넌트 역할 표기.
* [ ] **기술 스택 선정 이유:** 왜 Spark/Kafka/dbt/Airflow를 선택했는지 대안 기술과의 비교 명시.
* [ ] **멱등성 및 장애 복구 증명:** 재실행 시 데이터 중복 방지 로직과 체크포인트/백필 전략 설명.
* [ ] **데이터 품질 검증:** dbt test 또는 Great Expectations 도입 결과 포함.
* [ ] **수치 기반 성과:** 처리량(RPS), 데이터 용량(GB/TB), 지연시간(Latency), 비용 절감률 수치화.

---

## 5. 🎯 시스템 설계형 면접 질문 (Top 5)

기술 요소 하나하나를 묻는 질문과 별개로, 실제 면접에서는 아래처럼 시나리오를 던지고 전체 아키텍처를 설계하도록 요구하는 경우가 많습니다. 화이트보드에 다이어그램을 그리며 답하는 연습을 해두세요.

1. **아키텍처:** "1초에 10만 건 인입되는 로그를 실시간 집계하고 일별 마트로도 쌓아야 합니다. 어떻게 아키텍처를 설계하시겠습니까?"
2. **트러블슈팅:** "Spark 잡에서 99%까지 진행되다가 마지막 1개 태스크가 끝나지 않는 현상의 원인과 해결책은?"
3. **오케스트레이션:** "Airflow DAG가 과거 일자 데이터를 재처리할 때 중복이 발생하지 않도록 어떻게 멱등성을 보장하나요?"
4. **DW 최적화:** "Cloud DW(Snowflake/BigQuery)에서 쿼리 비용이 과도하게 발생할 때 파티셔닝과 클러스터링으로 어떻게 해결하나요?"
5. **데이터 정합성:** "Kafka Consumer에서 At-least-once 방식을 사용할 때 발생할 수 있는 중복 문제를 데이터베이스 단에서 어떻게 해결하나요?"

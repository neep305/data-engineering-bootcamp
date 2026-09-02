# 📂 Week 16: 대용량 분산 처리 & Month 4 종합 미션

---

## 1. 🎯 학습 목표
* PySpark의 메모리 구조(Storage Memory vs Execution Memory)와 튜닝 파라미터를 마스터합니다.
* Data Skew 해결, Broadcast Join, 최적 파티셔닝 전략을 종합 적용합니다.
* **[Month 4 미션]:** 1GB 이상의 불균형(Skewed) 벤치마크 로그 데이터를 Spark 클러스터로 고속 정제 및 파티셔닝 적재하는 파이프라인을 완성합니다.

---

## 2. 📖 핵심 튜닝 파라미터 요약

| 파라미터 | 권장 설정 가이드 |
| :--- | :--- |
| `spark.sql.shuffle.partitions` | 기본값(200) 대신 데이터 크기에 맞춰 파티션당 100~200MB가 되도록 설정 (예: 100GB / 200MB = 500) |
| `spark.sql.autoBroadcastJoinThreshold` | Broadcast Join을 자동 허용할 최대 테이블 크기 (기본 10MB -> 필요 시 50~100MB로 상향) |
| `spark.sql.adaptive.enabled` | Spark 3.x의 AQE(Adaptive Query Execution)를 활성화(`true`)하여 런타임에 Skew 및 파티션 자동 병합 |

---

## 3. 🏆 Month 4 종합 미션 과제
* **시나리오:** 특정 인기 상품 ID 및 비로그인 유저(`user_id = NULL`)의 이벤트가 전체의 70%를 차지하는 5천만 건의 클릭스트림 로그 데이터셋 최적화.
* **필수 요구사항:**
  1. AQE(`spark.sql.adaptive.enabled=true`) 설정 및 Salting 기법 적용.
  2. 작은 카테고리 마스터 테이블과 Broadcast Join 연계.
  3. 날짜 및 카테고리별 디렉토리 파티션 구조(`year=.../category=.../`)로 Snappy 압축 기반 Parquet 저장.
  4. 튜닝 전후 실행 시간, GC Time, Shuffle Spill 지표 개선 보고서 작성.

---

## 4. 🎯 기술 면접 & 실무 Q&A
* **Q: Spark 3.0의 AQE(Adaptive Query Execution)가 해결해주는 세 가지 핵심 문제는?**
  * **A:** 1) 런타임 통계를 기반으로 작은 파티션들을 자동으로 병합(Dynamically Coalescing Shuffle Partitions), 2) 조인 대상 테이블의 실제 크기를 보고 소트 머지 조인을 브로드캐스트 조인으로 동적 전환(Dynamically Converting Sort-Merge Join to Broadcast Join), 3) 특정 파티션에 데이터가 몰린 경우 자동으로 해당 파티션을 분할 처리(Dynamically Optimizing Skew Joins)합니다.

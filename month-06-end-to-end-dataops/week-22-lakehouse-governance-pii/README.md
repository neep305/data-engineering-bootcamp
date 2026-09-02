# 📂 Week 22: 저장, 변환 및 데이터 레이크하우스 구축 (Governance & PII)

---

## 1. 🎯 학습 목표
* 메달리온 아키텍처(Medallion: Bronze/Raw → Silver/Cleaned → Gold/Marts)를 Cloud DW 상에 구현합니다.
* 개인정보(PII: 이메일, 전화번호, 주민번호 등)의 마스킹 및 해싱 암호화 파이프라인을 구축합니다.
* 데이터 거버넌스(Data Governance), 접근 제어 정책(RBAC/ABAC) 및 카탈로그 태깅을 적용합니다.

---

## 2. 📖 핵심 개념 요약

### 1) Medallion Architecture
* **Bronze (Raw):** 원본 데이터 그대로 저장 (Append-only).
* **Silver (Cleaned/Enriched):** 스키마 정형화, 결측치/중복 제거, PII 마스킹 완료.
* **Gold (Aggregated Marts):** 비즈니스 관점의 최종 스타 스키마 및 집계 뷰 (BI 서빙용).

---

## 3. 💻 실전 예시 코드

### [PII 암호화 및 비즈니스 마트 뷰 생성]
```sql
-- Silver 계층: PII 데이터 마스킹 및 솔팅 단방향 해싱
CREATE OR REPLACE VIEW silver.v_users AS
SELECT
    user_id,
    -- 솔트를 포함한 SHA-256 단방향 해싱 (분석용 조인 가능, 역추적 불가)
    SHA2(CONCAT(email, 'ORGANIZATION_SECURE_SALT_2026'), 256) AS hashed_email,
    -- 전화번호 가운데 마스킹 (010-****-1234)
    CONCAT(SUBSTRING(phone_number, 1, 3), '-****-', SUBSTRING(phone_number, 8, 4)) AS masked_phone,
    user_tier,
    signup_country,
    signup_timestamp
FROM bronze.raw_users;

-- Gold 계층: 마케팅 및 분석용 집계 마트
CREATE TABLE gold.mart_user_rfm_segments AS
SELECT
    u.user_id,
    u.user_tier,
    DATEDIFF('day', MAX(o.order_date), CURRENT_DATE) AS recency_days,
    COUNT(o.order_id) AS frequency_count,
    COALESCE(SUM(o.total_amount), 0) AS monetary_total
FROM silver.v_users u
LEFT JOIN silver.fct_orders o ON u.user_id = o.user_id
GROUP BY u.user_id, u.user_tier;
```

---

## 4. 🛠️ 실습 과제
1. Bronze 계층의 원본 고객 테이블에서 이메일과 전화번호를 안전하게 비식별화하는 dbt 변환 모델을 작성하세요.
2. 분석가 역할(Analyst Role)에게는 Gold 계층의 뷰만 조회 권한(SELECT)을 부여하고 Bronze 원본 테이블 조회를 차단하는 RBAC SQL을 작성하세요.

---

## 5. 🎯 기술 면접 & 실무 Q&A
* **Q: 데이터 엔지니어링에서 PII(개인식별정보)를 다룰 때 데이터 분석의 유용성을 해치지 않으면서 보안을 유지하는 방법은?**
  * **A:** 이메일이나 유저 ID 같은 식별자를 단순 마스킹(`***`)하면 유저별 행동 분석이나 테이블 간 조인이 불가능해집니다. 이를 해결하기 위해 비밀 솔트(Salt)를 결합한 결정론적 단방향 해싱(예: SHA-256)이나 가명화(Pseudonymization / Surrogate Token)를 적용하여 데이터의 조인 가능성(Joinability)을 보존하면서도 원본 개인정보 노출을 완벽히 차단합니다.

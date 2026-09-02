# 📂 Week 09: 클라우드 스토리지 & IAM 보안 설계 (AWS S3 & IAM)

> **💡 학습 가이드**  
> 모던 데이터 스택과 데이터 레이크의 토대가 되는 **Amazon S3 객체 스토리지**와 **최소 권한 원칙(Least Privilege) 기반 IAM 보안**을 마스터합니다.  
> 본 가이드는 **Boto3 기본 I/O & 멀티파트 업로드(Level 1)**부터 **수명 주기 정책 & KMS 암호화(Level 2)**, **STS AssumeRole & 정책 린터(Level 3)**, **S3 이벤트 알림 & 서버리스 트리거(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨에는 각각 3개씩, 총 12개의 실제 독립 실행 가능한 Python/JSON 스크립트 및 통합 검증 러너가 제공됩니다.**

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: S3 기본 연산 & 대용량 전송 (S3 & Boto3 Basics)]
  ├─ 01_s3_boto3_basics.py           👉 Boto3 버킷 생성 및 Hive 파티션 경로 객체 I/O
  ├─ 02_s3_multipart_upload.py       👉 500MB+ 대용량 파일 분할 병렬 Multipart Upload
  └─ 03_local_s3_mock_runner.py      👉 Level 1 통합 실행 러너

[Level 2: 스토리지 계층화 & 암호화 (Lifecycle & Security)]
  ├─ 01_s3_lifecycle_rules.py        👉 Standard ➔ IA ➔ Glacier ➔ 만료 비용 최적화 정책
  ├─ 02_s3_encryption_kms.py         👉 SSE-S3 vs SSE-KMS 휴지 상태 암호화 헤더 주입
  └─ 03_lifecycle_simulator.py       👉 10TB 데이터 레이크 기준 70% 비용 절감 시뮬레이터

[Level 3: 최소 권한 IAM & 임시 인증 (IAM & AssumeRole)]
  ├─ 01_iam_least_privilege_policy.json 👉 특정 S3 Prefix 한정 최소 권한 IAM 정책 JSON
  ├─ 02_assume_role_auth.py          👉 AWS STS AssumeRole 기반 임시 자격증명(Token) 발급
  └─ 03_policy_validator.py          👉 IAM Policy 와일드카드(*) 남용 자동 보안 감사기

[Level 4: 이벤트 기반 파이프라인 트리거 (Event Notifications)]
  ├─ 01_s3_event_notification_spec.json 👉 S3 ObjectCreated ➔ Lambda/SQS 이벤트 라우팅 명세
  ├─ 02_event_processor_lambda.py    👉 신규 파케이(Parquet) 파일 유입 실시간 처리 람다
  └─ 03_s3_event_pipeline_runner.py  👉 Week 09 전체 실습 자동화 마스터 검증 러너
```

---

## 🟢 Level 1: S3 기본 연산 & 대용량 전송

* 📄 [01_s3_boto3_basics.py](./level-01-s3-boto3/01_s3_boto3_basics.py)
* 📄 [02_s3_multipart_upload.py](./level-01-s3-boto3/02_s3_multipart_upload.py)
* 🚀 **실행 러너:** `python level-01-s3-boto3/03_local_s3_mock_runner.py`

---

## 🟡 Level 2: 스토리지 계층화 & 암호화

* 📄 [01_s3_lifecycle_rules.py](./level-02-lifecycle-security/01_s3_lifecycle_rules.py)
* 📄 [02_s3_encryption_kms.py](./level-02-lifecycle-security/02_s3_encryption_kms.py)
* 📄 [03_lifecycle_simulator.py](./level-02-lifecycle-security/03_lifecycle_simulator.py)

---

## 🟠 Level 3: 최소 권한 IAM & 임시 인증

* 📄 [01_iam_least_privilege_policy.json](./level-03-iam-least-privilege/01_iam_least_privilege_policy.json)
* 📄 [02_assume_role_auth.py](./level-03-iam-least-privilege/02_assume_role_auth.py)
* 📄 [03_policy_validator.py](./level-03-iam-least-privilege/03_policy_validator.py)

---

## 🔴 Level 4: 이벤트 기반 파이프라인 트리거

* 📄 [01_s3_event_notification_spec.json](./level-04-event-notifications/01_s3_event_notification_spec.json)
* 📄 [02_event_processor_lambda.py](./level-04-event-notifications/02_event_processor_lambda.py)
* 📄 [03_s3_event_pipeline_runner.py](./level-04-event-notifications/03_s3_event_pipeline_runner.py)
* 🚀 **통합 실행:** `python level-04-event-notifications/03_s3_event_pipeline_runner.py`

---

## 🛠️ 실습 과제

1. **[Level 1 과제]** [01_s3_boto3_basics.py](./level-01-s3-boto3/01_s3_boto3_basics.py)를 수정하여, 특정 접두사(`year=2026/`) 아래의 모든 객체 목록을 페이징(`list_objects_v2`)으로 조회하는 함수를 작성하세요.
2. **[Level 2 과제]** [01_s3_lifecycle_rules.py](./level-02-lifecycle-security/01_s3_lifecycle_rules.py)에 미완료 멀티파트 업로드 자동 중단(`AbortIncompleteMultipartUpload` 7일 후 삭제) 규칙을 추가하세요.
3. **[Level 3 과제]** [03_policy_validator.py](./level-03-iam-least-privilege/03_policy_validator.py)를 실행하여 `01_iam_least_privilege_policy.json`의 보안 점검 결과를 확인하세요.
4. **[Level 4 과제]** [02_event_processor_lambda.py](./level-04-event-notifications/02_event_processor_lambda.py)에서 삭제 이벤트(`ObjectRemoved:Delete`)가 발생했을 때 메타스토어 동기화 로그를 남기도록 확장하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: 데이터 엔지니어링 환경에서 IAM 장기 자격증명(AccessKey/SecretKey) 대신 IAM Role(STS AssumeRole)을 써야 하는 이유는?**
  * **A:** 소스 코드나 환경변수에 고정된 Access Key를 하드코딩하면 Git 커밋 실수나 서버 침해 시 키가 영구 탈취되어 막대한 AWS 비용 폭탄이나 데이터 유출 사고가 발생합니다. EC2 인스턴스 프로파일, EKS IRSA, 또는 STS AssumeRole을 사용하면 **1시간 등 짧은 유효기간을 갖는 임시 토큰이 자동 발급 및 순환(Rotation)**되므로 키 탈취 위협을 원천 차단할 수 있습니다.

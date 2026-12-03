# 📂 Week 09: 클라우드 스토리지 & IAM 보안 설계 (AWS S3 & IAM)

> **💡 학습 가이드**  
> 모던 데이터 스택과 데이터 레이크의 토대가 되는 **Amazon S3 객체 스토리지**와 **최소 권한 원칙(Least Privilege) 기반 IAM 보안**을 마스터합니다.  
> 본 가이드는 **Boto3 기본 I/O & 멀티파트 업로드(Level 1)**부터 **수명 주기 정책 & KMS 암호화(Level 2)**, **STS AssumeRole & 정책 린터(Level 3)**, **S3 이벤트 알림 & 서버리스 트리거(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨에는 각각 3개씩, 총 12개의 실제 독립 실행 가능한 Python/JSON 스크립트 및 통합 검증 러너가 제공됩니다.**

> **🐳 실제 AWS 대신 LocalStack 사용**  
> 모든 Python 스크립트는 **가짜 목(mock)이 아니라 실제 `boto3` API**를 호출합니다. 다만 대상이 실제 AWS 계정이 아니라 **로컬 Docker 로 띄운 AWS 에뮬레이터 [LocalStack](https://www.localstack.cloud/)** (`http://localhost:4566`)입니다.  
> → **비용 0원 · 실제 AWS 계정 불필요**이면서도 **create_bucket / multipart upload / lifecycle / SSE-KMS / IAM 정책 / STS AssumeRole / S3→SQS 이벤트**의 API 동작과 S3 시맨틱은 진짜이며, 실제 AWS 로 그대로 이식 가능합니다. (실제 AWS 전환 시 `aws_config.py` 의 `endpoint_url` 만 제거하고 자격증명을 실제 키/IAM Role 로 바꾸면 됩니다.)

---

## ⚙️ 실습 환경 준비

```bash
# 1) LocalStack 실행 (S3 / IAM / STS / SQS / KMS / Lambda)
#    ※ community edition 3.8.x 사용 (라이선스 불필요·무료). 최신 태그는 라이선스를 요구할 수 있음.
docker run -d --name week09_localstack -p 4566:4566 \
  -e SERVICES=s3,iam,sts,lambda,sqs,kms \
  localstack/localstack:3.8.1

# 2) 의존성 설치
pip install -r requirements.txt

# 3) 상태 확인 (모든 서비스 available 여야 함)
curl -s http://localhost:4566/_localstack/health

# 4) 전체 실습 일괄 실행/검증
python level-04-event-notifications/03_s3_event_pipeline_runner.py
```

> **⚠️ LocalStack community edition 한계 (정직한 caveat)**
> - **IAM 런타임 강제(enforcement)는 Pro 전용**입니다 (`ENFORCE_IAM=1` 은 라이선스 필요). 따라서 community 에서는 임시 자격증명으로 범위 밖 S3 호출을 해도 API 레벨에서 실제로 차단되지 않습니다. Level 3 스크립트는 이를 그대로 출력하고, 정책 JSON 이 **정의하는** 최소 권한 경계는 AWS 평가 규칙(명시적 Deny > Allow > 묵시적 Deny)을 충실히 재현한 **로컬 정책 평가 엔진**으로 실제 증명합니다.
> - `list_objects_v2` 의 **작은 `MaxKeys` + ContinuationToken** 조합에 버그가 있어(2페이지가 빈 응답) Level 1 Paginator 는 PageSize 를 강제하지 않습니다. 실제 AWS 에서는 정상 동작합니다.
> - `boto3` 1.36+ 의 기본 CRC32 요청 체크섬이 구버전 LocalStack 과 충돌하므로 `aws_config.py` 에서 `request_checksum_calculation="when_required"` 로 설정했습니다.

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: S3 기본 연산 & 대용량 전송 (S3 & Boto3 Basics)]
  ├─ 01_s3_boto3_basics.py           👉 Boto3 버킷 생성·Hive 파티션 객체 I/O·Paginator prefix 조회
  ├─ 02_s3_multipart_upload.py       👉 실제 Multipart Upload(5MB 파트) + MD5 체크섬 무결성 검증
  └─ 03_local_s3_mock_runner.py      👉 Level 1 통합 실행 러너

[Level 2: 스토리지 계층화 & 암호화 (Lifecycle & Security)]
  ├─ 01_s3_lifecycle_rules.py        👉 Standard ➔ IA ➔ Glacier ➔ 만료 비용 최적화 정책
  ├─ 02_s3_encryption_kms.py         👉 SSE-S3 vs SSE-KMS 휴지 상태 암호화 헤더 주입
  └─ 03_lifecycle_simulator.py       👉 10TB 데이터 레이크 기준 70% 비용 절감 시뮬레이터

[Level 3: 최소 권한 IAM & 임시 인증 (IAM & AssumeRole)]
  ├─ 01_iam_least_privilege_policy.json 👉 특정 S3 Prefix 한정 최소 권한 IAM 정책 JSON
  ├─ 02_assume_role_auth.py          👉 실제 IAM 정책/Role 생성 → STS AssumeRole 임시 자격증명 → 경계 검증
  └─ 03_policy_validator.py          👉 IAM Policy 와일드카드(*) 남용 자동 보안 감사기

[Level 4: 이벤트 기반 파이프라인 트리거 (Event Notifications)]
  ├─ 01_s3_event_notification_spec.json 👉 S3 ObjectCreated/Removed ➔ SQS 이벤트 라우팅 참고 명세
  ├─ 02_event_processor_lambda.py    👉 실제 S3→SQS 알림 구성 + 큐 폴링 + 이벤트 처리(생성/삭제)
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

1. **[Level 1 과제]** 특정 접두사(`year=2026/`) 아래 모든 객체를 페이징(`list_objects_v2` Paginator)으로 조회 → ✅ [01_s3_boto3_basics.py](./level-01-s3-boto3/01_s3_boto3_basics.py) `list_objects_by_prefix()` 에 실제 구현되어 있습니다. 직접 다른 prefix 로 바꿔 실행해 보세요.
2. **[Level 2 과제]** 미완료 멀티파트 업로드 자동 중단(`AbortIncompleteMultipartUpload` 7일) 규칙 추가 → ✅ [01_s3_lifecycle_rules.py](./level-02-lifecycle-security/01_s3_lifecycle_rules.py) 에 포함되어 `get_bucket_lifecycle_configuration` 으로 검증됩니다.
3. **[Level 3 과제]** [03_policy_validator.py](./level-03-iam-least-privilege/03_policy_validator.py)를 실행하여 `01_iam_least_privilege_policy.json`의 보안 점검 결과를 확인하세요. 추가로 [02_assume_role_auth.py](./level-03-iam-least-privilege/02_assume_role_auth.py) 의 `evaluate_policy()` 로 실제 Allow/Deny 경계를 확인해 보세요.
4. **[Level 4 과제]** 삭제 이벤트(`ObjectRemoved:Delete`) 발생 시 메타스토어 동기화 로그 → ✅ [02_event_processor_lambda.py](./level-04-event-notifications/02_event_processor_lambda.py) `process_s3_event()` 에 구현되어 실제 SQS 삭제 이벤트로 검증됩니다.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: 데이터 엔지니어링 환경에서 IAM 장기 자격증명(AccessKey/SecretKey) 대신 IAM Role(STS AssumeRole)을 써야 하는 이유는?**
  * **A:** 소스 코드나 환경변수에 고정된 Access Key를 하드코딩하면 Git 커밋 실수나 서버 침해 시 키가 영구 탈취되어 막대한 AWS 비용 폭탄이나 데이터 유출 사고가 발생합니다. EC2 인스턴스 프로파일, EKS IRSA, 또는 STS AssumeRole을 사용하면 **1시간 등 짧은 유효기간을 갖는 임시 토큰이 자동 발급 및 순환(Rotation)**되므로 키 탈취 위협을 원천 차단할 수 있습니다.

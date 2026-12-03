#!/usr/bin/env python3
"""
Week 10 - Level 1: Cloud DW 파티셔닝 & 클러스터링 실행 러너 (Google BigQuery)

이 스크립트는 실제 BigQuery에 연결하여 동봉된 .sql 파일을 실행합니다.
로컬 에뮬레이터가 없으므로, 학습자 본인의 Google Cloud 프로젝트(무료 등급)와
서비스 계정 키가 필요합니다. 자세한 설정은 상위 폴더 README.md의
'환경 설정 (실제 계정 필요)' 섹션을 참고하세요.

필요한 환경 변수:
  - GOOGLE_APPLICATION_CREDENTIALS : 서비스 계정 JSON 키 파일 경로
  - BQ_PROJECT_ID                  : BigQuery 프로젝트 ID
  - BQ_DATASET                     : 실습용 데이터셋 이름 (미리 생성해 두세요)
"""
import os
import sys

REQUIRED_ENV = ["GOOGLE_APPLICATION_CREDENTIALS", "BQ_PROJECT_ID", "BQ_DATASET"]

ENV_HELP = """
------------------------------------------------------------------------------
⚠️  BigQuery 접속에 필요한 환경 변수가 설정되지 않았습니다.

  이 주차(Week 10)는 커밋된 코드만으로 로컬에서 검증할 수 없는 유일한 주차입니다.
  BigQuery/Snowflake는 상용 클라우드 서비스이며 신뢰할 수 있는 무료 로컬
  에뮬레이터가 없습니다. 따라서 학습자 본인 계정으로 직접 실행해야 합니다.

  아래 환경 변수를 설정한 뒤 다시 실행하세요:
    export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account.json"
    export BQ_PROJECT_ID="your-gcp-project-id"
    export BQ_DATASET="week10_dw_lab"

  무료 계정/데이터셋 생성 방법과 비용 안전 수칙은 상위 폴더의
  README.md > '환경 설정 (실제 계정 필요)' 섹션을 참고하세요.
------------------------------------------------------------------------------
""".rstrip()

SQL_FILES = [
    ("01_partition_clustering_ddl.sql", "파티션/클러스터 테이블 생성 및 조회"),
    ("02_partition_pruning_test.sql", "Partition Pruning 스캔 바이트 비교 (Dry Run)"),
]


def die(msg: str) -> None:
    print(msg)
    sys.exit(1)


def check_env() -> None:
    missing = [v for v in REQUIRED_ENV if not os.environ.get(v)]
    if missing:
        die(f"❌ 누락된 환경 변수: {', '.join(missing)}\n{ENV_HELP}")


def load_bigquery():
    try:
        from google.cloud import bigquery  # noqa: F401
        return bigquery
    except ImportError:
        die(
            "❌ google-cloud-bigquery 패키지를 찾을 수 없습니다.\n"
            "   먼저 의존성을 설치하세요:  pip install -r ../requirements.txt"
        )


def split_statements(sql: str):
    """라인 주석(--)을 제거하고 세미콜론 단위로 문장을 분리합니다."""
    cleaned = []
    for line in sql.splitlines():
        idx = line.find("--")
        if idx >= 0:
            line = line[:idx]
        cleaned.append(line)
    text = "\n".join(cleaned)
    return [s.strip() for s in text.split(";") if s.strip()]


def print_rows(rows, schema) -> None:
    cols = [f.name for f in schema]
    if not cols:
        return
    print(" | ".join(f"{c:<22}" for c in cols))
    print("-" * (24 * len(cols)))
    for row in rows:
        print(" | ".join(f"{str(row[c]):<22}" for c in cols))
    print()


def main() -> None:
    check_env()
    bigquery = load_bigquery()

    project = os.environ["BQ_PROJECT_ID"]
    dataset = os.environ["BQ_DATASET"]
    script_dir = os.path.dirname(os.path.abspath(__file__))

    try:
        client = bigquery.Client(project=project)
    except Exception as exc:  # noqa: BLE001
        die(f"❌ BigQuery 클라이언트 생성 실패: {exc}\n{ENV_HELP}")

    default_dataset = f"{project}.{dataset}"

    for filename, title in SQL_FILES:
        print("=" * 78)
        print(f"📄 [{title}] - {filename}")
        print("=" * 78)
        with open(os.path.join(script_dir, filename), "r", encoding="utf-8") as f:
            statements = split_statements(f.read())

        is_pruning_test = filename.startswith("02_")

        for stmt in statements:
            try:
                if is_pruning_test:
                    # Dry Run: 실제 과금/실행 없이 스캔 예상 바이트만 확인
                    job_config = bigquery.QueryJobConfig(
                        dry_run=True,
                        use_query_cache=False,
                        default_dataset=default_dataset,
                    )
                    job = client.query(stmt, job_config=job_config)
                    gib = job.total_bytes_processed / (1024 ** 3)
                    print("🔎 (DRY RUN) 예상 스캔 바이트: "
                          f"{job.total_bytes_processed:,} bytes ({gib:.6f} GiB)")
                    print(f"    쿼리: {' '.join(stmt.split())[:90]}...\n")
                else:
                    job_config = bigquery.QueryJobConfig(default_dataset=default_dataset)
                    job = client.query(stmt, job_config=job_config)
                    result = job.result()
                    if result.schema:
                        print_rows(list(result), result.schema)
            except Exception as exc:  # noqa: BLE001
                die(
                    "❌ 쿼리 실행 중 오류가 발생했습니다.\n"
                    f"   문장: {' '.join(stmt.split())[:120]}\n"
                    f"   원인: {exc}\n"
                    "   데이터셋 이름/권한을 확인하고, 비용이 걱정되면 콘솔에서 "
                    "쿼리 예산 알림을 설정하세요."
                )

    print("🎉 Week 10 - Level 1 (BigQuery) 실습 완료!")


if __name__ == "__main__":
    main()

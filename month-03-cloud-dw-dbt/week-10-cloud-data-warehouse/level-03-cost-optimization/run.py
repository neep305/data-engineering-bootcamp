#!/usr/bin/env python3
"""
Week 10 - Level 3: DW 비용 최적화 러너 (Google BigQuery)

두 부분으로 구성됩니다:
  1) 오프라인 비용 추정기(OFFLINE ESTIMATOR): 실제 연결 없이 순수 파이썬으로
     스캔 바이트 -> USD 비용을 계산합니다. (자격 증명 불필요)
  2) 라이브 Dry Run(LIVE): 실제 BigQuery 에 연결하여 안티패턴/최적화 쿼리의
     예상 스캔 바이트를 비교합니다. (자격 증명 필요, Dry Run 이라 과금 없음)

필요한 환경 변수 (라이브 부분):
  - GOOGLE_APPLICATION_CREDENTIALS : 서비스 계정 JSON 키 파일 경로
  - BQ_PROJECT_ID                  : BigQuery 프로젝트 ID
  - BQ_DATASET                     : 실습용 데이터셋 이름
자세한 내용은 상위 폴더 README.md 의 '환경 설정 (실제 계정 필요)' 섹션 참고.
"""
import os
import sys

REQUIRED_ENV = ["GOOGLE_APPLICATION_CREDENTIALS", "BQ_PROJECT_ID", "BQ_DATASET"]

# BigQuery 온디맨드 요금 (2025 기준, 리전별로 다를 수 있음): 약 $6.25 / TiB 스캔.
# 매월 첫 1 TiB 는 무료. 정확한 요금은 공식 가격 페이지에서 확인하세요.
ON_DEMAND_USD_PER_TIB = 6.25

ENV_HELP = """
------------------------------------------------------------------------------
⚠️  라이브 Dry Run 에 필요한 BigQuery 환경 변수가 설정되지 않았습니다.

  (오프라인 비용 추정기는 자격 증명 없이도 위에서 이미 실행되었습니다.)

  라이브 부분을 실행하려면 아래 환경 변수를 설정하세요:
    export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account.json"
    export BQ_PROJECT_ID="your-gcp-project-id"
    export BQ_DATASET="week10_dw_lab"

  Week 10 은 로컬 에뮬레이터가 없어 학습자 본인 계정으로 직접 검증해야 하는
  유일한 주차입니다. 자세한 방법은 상위 폴더 README.md 를 참고하세요.
------------------------------------------------------------------------------
""".rstrip()

SQL_FILES = [
    ("01_query_cost_anti_patterns.sql", "비용 안티패턴 (스캔 바이트 급증)"),
    ("02_cost_optimized_query.sql", "비용 최적화 쿼리 (컬럼 한정 + 파티션 Pruning)"),
]


def die(msg: str) -> None:
    print(msg)
    sys.exit(1)


# ------------------------------------------------------------------------------
# 1) 오프라인 비용 추정기 (실제 연결 불필요, 순수 파이썬)
# ------------------------------------------------------------------------------
def estimate_cost_usd(bytes_scanned: int, usd_per_tib: float = ON_DEMAND_USD_PER_TIB) -> float:
    """스캔 바이트를 온디맨드 USD 비용으로 환산 (무료 등급 미반영, 단순 추정)."""
    tib = bytes_scanned / (1024 ** 4)
    return tib * usd_per_tib


def run_offline_estimator() -> None:
    print("=" * 78)
    print("🧮 [OFFLINE ESTIMATOR] 스캔 바이트 -> 비용 추정 (자격 증명 불필요)")
    print("=" * 78)
    print(f"  기준 요금: ${ON_DEMAND_USD_PER_TIB:.2f} / TiB (온디맨드)\n")
    print(f"  {'스캔량':<14}{'바이트':>22}{'추정 비용(USD)':>18}")
    print("  " + "-" * 52)
    samples = [
        ("100 MB", 100 * 1024 ** 2),
        ("1 GB", 1 * 1024 ** 3),
        ("100 GB", 100 * 1024 ** 3),
        ("1 TB", 1 * 1024 ** 4),
        ("10 TB", 10 * 1024 ** 4),
    ]
    for label, nbytes in samples:
        print(f"  {label:<14}{nbytes:>22,}{estimate_cost_usd(nbytes):>17.4f}")
    print("\n  💡 SELECT * 로 50개 컬럼을 모두 읽으면 필요한 2개 컬럼만 읽을 때 대비")
    print("     스캔 바이트가 수십 배로 늘어 그대로 비용이 됩니다.\n")


# ------------------------------------------------------------------------------
# 2) 라이브 Dry Run (실제 BigQuery 연결)
# ------------------------------------------------------------------------------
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
    print(" | ".join(f"{c:<20}" for c in cols))
    print("-" * (22 * len(cols)))
    for row in rows:
        print(" | ".join(f"{str(row[c]):<20}" for c in cols))
    print()


def run_live() -> None:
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
        print(f"📄 [LIVE] [{title}] - {filename}")
        print("=" * 78)
        with open(os.path.join(script_dir, filename), "r", encoding="utf-8") as f:
            statements = split_statements(f.read())

        for stmt in statements:
            is_select = stmt.lstrip().upper().startswith(("SELECT", "WITH"))
            try:
                if is_select:
                    # SELECT 는 Dry Run 으로 스캔 바이트만 확인 (과금 없음)
                    job_config = bigquery.QueryJobConfig(
                        dry_run=True,
                        use_query_cache=False,
                        default_dataset=default_dataset,
                    )
                    job = client.query(stmt, job_config=job_config)
                    gib = job.total_bytes_processed / (1024 ** 3)
                    usd = estimate_cost_usd(job.total_bytes_processed)
                    print(f"🔎 (DRY RUN) 스캔 예상: {job.total_bytes_processed:,} bytes "
                          f"({gib:.6f} GiB) ≈ ${usd:.6f}")
                    print(f"    쿼리: {' '.join(stmt.split())[:90]}...\n")
                else:
                    # CREATE/INSERT 등 DDL/DML 은 실제 실행 (테이블 준비)
                    job_config = bigquery.QueryJobConfig(default_dataset=default_dataset)
                    client.query(stmt, job_config=job_config).result()
            except Exception as exc:  # noqa: BLE001
                die(
                    "❌ 쿼리 실행 중 오류가 발생했습니다.\n"
                    f"   문장: {' '.join(stmt.split())[:120]}\n"
                    f"   원인: {exc}\n"
                    "   데이터셋 이름/권한을 확인하세요."
                )

    print("🎉 Week 10 - Level 3 (BigQuery) 실습 완료!")


def main() -> None:
    run_offline_estimator()  # 자격 증명 없이도 항상 실행
    run_live()               # 자격 증명 필요


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Week 10 - Level 2: External Tables & COPY INTO 벌크 로드 러너 (Snowflake)

이 스크립트는 실제 Snowflake 계정에 연결하여 동봉된 .sql 파일을 실행합니다.
로컬 에뮬레이터가 없으므로, 학습자 본인의 Snowflake 무료 트라이얼 계정이 필요합니다.
또한 외부 스테이지(External Stage)는 학습자 소유의 S3/GCS/Azure 버킷을 가리켜야
실제 데이터가 조회/적재됩니다. 자세한 설정은 상위 폴더 README.md 의
'환경 설정 (실제 계정 필요)' 섹션을 참고하세요.

필요한 환경 변수:
  - SNOWFLAKE_ACCOUNT    : 계정 식별자 (예: ab12345.ap-northeast-2.aws)
  - SNOWFLAKE_USER       : 사용자 이름
  - SNOWFLAKE_PASSWORD   : 비밀번호
  - SNOWFLAKE_WAREHOUSE  : 사용할 웨어하우스 (예: COMPUTE_WH)
  - SNOWFLAKE_DATABASE   : 사용할 데이터베이스
선택 환경 변수:
  - SNOWFLAKE_SCHEMA     : 스키마 (기본값 PUBLIC)
  - SNOWFLAKE_ROLE       : 역할 (미지정 시 기본 역할)
"""
import os
import sys

REQUIRED_ENV = [
    "SNOWFLAKE_ACCOUNT",
    "SNOWFLAKE_USER",
    "SNOWFLAKE_PASSWORD",
    "SNOWFLAKE_WAREHOUSE",
    "SNOWFLAKE_DATABASE",
]

ENV_HELP = """
------------------------------------------------------------------------------
⚠️  Snowflake 접속에 필요한 환경 변수가 설정되지 않았습니다.

  이 주차(Week 10)는 커밋된 코드만으로 로컬에서 검증할 수 없는 유일한 주차입니다.
  Snowflake 는 상용 클라우드 서비스이며 신뢰할 수 있는 무료 로컬 에뮬레이터가
  없습니다. 따라서 학습자 본인의 무료 트라이얼 계정으로 직접 실행해야 합니다.

  아래 환경 변수를 설정한 뒤 다시 실행하세요:
    export SNOWFLAKE_ACCOUNT="ab12345.ap-northeast-2.aws"
    export SNOWFLAKE_USER="your_user"
    export SNOWFLAKE_PASSWORD="your_password"
    export SNOWFLAKE_WAREHOUSE="COMPUTE_WH"
    export SNOWFLAKE_DATABASE="WEEK10_DW_LAB"
    export SNOWFLAKE_SCHEMA="PUBLIC"        # 선택
    export SNOWFLAKE_ROLE="SYSADMIN"        # 선택

  주의: 이 레벨의 외부 스테이지/외부 테이블은 학습자 소유의 S3/GCS/Azure 버킷과
  Storage Integration 을 가리키도록 .sql 파일의 URL 을 수정해야 실제로 동작합니다.

  트라이얼 계정 생성 방법과 비용 안전 수칙(웨어하우스 자동 SUSPEND 등)은
  상위 폴더 README.md > '환경 설정 (실제 계정 필요)' 섹션을 참고하세요.
------------------------------------------------------------------------------
""".rstrip()

SQL_FILES = [
    ("01_external_table_ddl.sql", "External Stage + External Table 생성"),
    ("02_copy_into_bulk_load.sql", "COPY INTO 벌크 적재"),
]


def die(msg: str) -> None:
    print(msg)
    sys.exit(1)


def check_env() -> None:
    missing = [v for v in REQUIRED_ENV if not os.environ.get(v)]
    if missing:
        die(f"❌ 누락된 환경 변수: {', '.join(missing)}\n{ENV_HELP}")


def load_connector():
    try:
        import snowflake.connector  # noqa: F401
        return snowflake.connector
    except ImportError:
        die(
            "❌ snowflake-connector-python 패키지를 찾을 수 없습니다.\n"
            "   먼저 의존성을 설치하세요:  pip install -r ../requirements.txt"
        )


def connect(connector):
    params = dict(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user=os.environ["SNOWFLAKE_USER"],
        password=os.environ["SNOWFLAKE_PASSWORD"],
        warehouse=os.environ["SNOWFLAKE_WAREHOUSE"],
        database=os.environ["SNOWFLAKE_DATABASE"],
        schema=os.environ.get("SNOWFLAKE_SCHEMA", "PUBLIC"),
    )
    if os.environ.get("SNOWFLAKE_ROLE"):
        params["role"] = os.environ["SNOWFLAKE_ROLE"]
    try:
        return connector.connect(**params)
    except Exception as exc:  # noqa: BLE001
        die(f"❌ Snowflake 연결 실패: {exc}\n{ENV_HELP}")


def print_cursor(cur) -> None:
    if not cur.description:
        return
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    print(" | ".join(f"{c:<22}" for c in cols))
    print("-" * (24 * len(cols)))
    for r in rows:
        print(" | ".join(f"{str(v):<22}" for v in r))
    print()


def main() -> None:
    check_env()
    connector = load_connector()
    conn = connect(connector)
    script_dir = os.path.dirname(os.path.abspath(__file__))

    try:
        for filename, title in SQL_FILES:
            print("=" * 78)
            print(f"📄 [{title}] - {filename}")
            print("=" * 78)
            with open(os.path.join(script_dir, filename), "r", encoding="utf-8") as f:
                sql = f.read()
            try:
                # execute_string 은 세미콜론으로 구분된 여러 문장을 순차 실행합니다.
                for cur in conn.execute_string(sql):
                    print_cursor(cur)
            except Exception as exc:  # noqa: BLE001
                die(
                    "❌ 쿼리 실행 중 오류가 발생했습니다.\n"
                    f"   파일: {filename}\n"
                    f"   원인: {exc}\n"
                    "   외부 스테이지 URL/Storage Integration 및 권한을 확인하세요."
                )
    finally:
        conn.close()

    print("🎉 Week 10 - Level 2 (Snowflake) 실습 완료!")


if __name__ == "__main__":
    main()

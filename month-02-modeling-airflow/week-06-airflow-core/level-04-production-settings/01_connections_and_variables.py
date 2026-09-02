#!/usr/bin/env python3
"""
Week 06 - Level 4 - 실습 01: Airflow Connection & Variable 및 환경변수 주입 모범 패턴
"""
import os
import json

class AirflowConfigManager:
    """Airflow UI / CLI / 환경변수를 통합 조회하는 설정 관리자"""
    _vars = {
        "BATCH_SIZE": "5000",
        "ENABLE_DATA_QUALITY_CHECK": "true"
    }

    _conns = {
        "postgres_dw": {
            "conn_type": "postgres",
            "host": "dw.internal.company.net",
            "schema": "analytics",
            "login": "de_etl_user",
            "port": 5432
        }
    }

    @classmethod
    def get_variable(cls, key: str, default_val: str = None) -> str:
        # 환경변수 AIRFLOW_VAR_<KEY> 우선 조회
        env_key = f"AIRFLOW_VAR_{key.upper()}"
        if env_key in os.environ:
            print(f"🔒 [Env Override] Variable '{key}' 환경변수({env_key})에서 로드")
            return os.environ[env_key]
        return cls._vars.get(key, default_val)

    @classmethod
    def get_connection(cls, conn_id: str) -> dict:
        return cls._conns.get(conn_id, {})

def main():
    print("=" * 70)
    print("🚀 [Connections & Variables] 비밀정보 하드코딩 방지 및 환경변수 주입")
    print("=" * 70)

    # 1. Variable 조회
    batch_size = AirflowConfigManager.get_variable("BATCH_SIZE")
    print(f"📌 BATCH_SIZE 설정값: {batch_size}")

    # 2. Connection 조회 (비밀번호 및 호스트 정보 격리)
    conn = AirflowConfigManager.get_connection("postgres_dw")
    print(f"🔌 PostgreSQL DW 접속 정보 (암호화 보관): {conn['login']}@{conn['host']}:{conn['port']}/{conn['schema']}")

    # 3. 환경변수 오버라이드 테스트
    os.environ["AIRFLOW_VAR_BATCH_SIZE"] = "20000"
    overridden = AirflowConfigManager.get_variable("BATCH_SIZE")
    print(f"⚡ 프로덕션 환경변수 오버라이드 적용 결과: {overridden}")

    print("\n🎉 Level 4 - 01 실습 완료!")

if __name__ == "__main__":
    main()

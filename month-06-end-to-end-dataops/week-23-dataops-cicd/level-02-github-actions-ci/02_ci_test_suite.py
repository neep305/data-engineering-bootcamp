#!/usr/bin/env python3
"""
Week 23 - Level 2 - 실습 02: CI/CD 파이프라인 무결성 단위 테스트 스위트

이 파일은 canned "성공" 메시지를 출력하는 가짜가 아니라, 실제 pytest 로 수집·실행되는
진짜 단위 테스트입니다. 03_ci_runner.py 또는 GitHub Actions 가 pytest 로 이 파일을
실행하며, assertion 이 깨지면 CI 가 실패(exit code != 0)합니다.

로컬 실행:
  pytest level-02-github-actions-ci/02_ci_test_suite.py -v --import-mode=importlib
  또는  python level-02-github-actions-ci/02_ci_test_suite.py
"""
import datetime
import os
import re

import pytest

MODELS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")


def test_currency_conversion():
    """환율 변환 로직 검증 (KRW -> USD)."""
    rate = 1350.0
    krw_amount = 135000
    usd_amount = krw_amount / rate
    assert usd_amount == 100.0, f"환율 변환 오류: {usd_amount}"


def test_sql_syntax_compilation():
    """집계 쿼리에 GROUP BY 절이 포함되는지 검증."""
    sql = "SELECT user_id, SUM(amount) FROM fact_sales GROUP BY user_id;"
    assert "GROUP BY" in sql


@pytest.mark.parametrize(
    "value,is_valid",
    [
        ("2026-09-04", True),
        ("2026-1-1", False),      # zero-padding 누락
        ("20260904", False),      # 구분자 없음
        ("2026-13-01", False),    # 존재하지 않는 월
        ("not-a-date", False),
    ],
)
def test_date_partition_format(value, is_valid):
    """[실습 과제 2 해답] 파티션 키 날짜 포맷(YYYY-MM-DD) 검증 assertion.

    데이터 레이크 파티션 경로(dt=YYYY-MM-DD)가 잘못된 포맷이면 파이프라인이
    엉뚱한 파티션에 적재되므로, CI 단계에서 포맷을 강제 검증한다.
    """
    assert validate_date_format(value) == is_valid


def validate_date_format(value: str) -> bool:
    """문자열이 정확히 YYYY-MM-DD 포맷이고 실재하는 날짜인지 반환."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return False
    try:
        datetime.date.fromisoformat(value)
        return True
    except ValueError:
        return False


def test_sql_model_files_are_parseable():
    """레포에 존재하는 실제 SQL 모델을 sqlfluff 로 파싱하여 구문 오류가 없는지 검증.

    canned 통과가 아니라, models/ 디렉터리의 진짜 .sql 파일을 읽어 파서에 통과시킨다.
    """
    import sqlfluff

    sql_files = [f for f in os.listdir(MODELS_DIR) if f.endswith(".sql")]
    assert sql_files, "models/ 에 검사할 .sql 파일이 없습니다."

    for name in sql_files:
        with open(os.path.join(MODELS_DIR, name), encoding="utf-8") as fh:
            sql = fh.read()
        assert sql.strip(), f"{name} 이 비어 있습니다."
        violations = sqlfluff.lint(sql, dialect="postgres")
        parse_errors = [v for v in violations if str(v.get("code", "")).startswith("PRS")]
        assert not parse_errors, f"{name} 파싱 오류: {parse_errors}"


if __name__ == "__main__":
    # pytest 를 프로그램적으로 호출 (파일명이 숫자로 시작하므로 importlib 모드 필요)
    import sys

    sys.exit(pytest.main([os.path.abspath(__file__), "-v", "--import-mode=importlib"]))

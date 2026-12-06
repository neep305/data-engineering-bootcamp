"""
Month 3 레슨 러너 자동 검증 (Week 12, 실제 dbt-core + dbt-duckdb, Docker/클라우드 계정 불필요)

- Week 12 Level 2: 실제 dbt seed/run 으로 마트 빌드
- Week 12 Level 3: 실제 dbt source freshness · 모델 계약 · Prometheus 지표 (4개 시나리오 기대 판정 자동 검증)
- Week 10(BigQuery/Snowflake 실계정 필요)은 CI 에 넣지 않습니다.
"""
import os
import shutil
import sys

import pytest

from conftest import REPO, assert_ok, run

W12 = REPO / "month-03-cloud-dw-dbt" / "week-12-cloud-elt-mission"

pytestmark = pytest.mark.dbt


def _dbt_env():
    pytest.importorskip("dbt.adapters.duckdb", reason="dbt-duckdb 가 설치되어 있지 않습니다 (tests/README.md 참고)")
    # 러너는 현재 파이썬 옆의 dbt 를 우선 사용하고, 없으면 PATH 에서 찾습니다.
    bin_dir = os.path.dirname(sys.executable)
    return {"PATH": bin_dir + os.pathsep + os.environ.get("PATH", ""), "DBT_SEND_ANONYMOUS_USAGE_STATS": "False"}


def _copy_level(lesson_copy, level):
    return lesson_copy(W12 / level)


def test_week12_level2_dbt_transform(lesson_copy):
    env = _dbt_env()
    lesson = _copy_level(lesson_copy, "level-02-dbt-transform")
    r = run([sys.executable, "run.py"], cwd=lesson, timeout=300, env=env)
    assert_ok(r, "fct_cloud_revenue_daily", "완료")


def test_week12_level3_observability(lesson_copy):
    env = _dbt_env()
    lesson = _copy_level(lesson_copy, "level-03-observability-freshness")
    shutil.rmtree(lesson / "metrics", ignore_errors=True)
    r = run([sys.executable, "run.py"], cwd=lesson, timeout=600, env=env)
    assert_ok(r, "✅ fresh", "✅ delayed", "✅ stale", "✅ drift", "data type mismatch", "Week 12 - Level 3 실습 완료")

    prom = (lesson / "metrics" / "week12_observability.prom").read_text(encoding="utf-8")
    from prometheus_client.parser import text_string_to_metric_families
    names = {fam.name for fam in text_string_to_metric_families(prom)}
    assert {"dbt_source_freshness_status", "dbt_schema_drift_columns", "dbt_model_contract_ok"} <= names

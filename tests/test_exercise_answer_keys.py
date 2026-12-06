"""
실습 과제 채점기(exercises/check.py) 자체 검증

각 주차 정답 파일(solutions/)을 채점기에 넣어 모두 통과하는지 확인합니다. 채점 기준이나 정답 중
한쪽만 바뀌어 어긋나는 것을 막는 회귀 테스트입니다. 학습자 작업 파일은 채점하지 않습니다.
"""
import sys

import pytest

from conftest import MONTH1, MONTH2, docker_available, run

NO_AIRFLOW = [
    (MONTH1 / "week-01-advanced-sql", []),
    (MONTH1 / "week-02-advanced-python", []),
    (MONTH1 / "week-03-linux-bash-git", []),
    (MONTH1 / "week-04-docker-month1-mission", ["--static-only"]),
    (MONTH2 / "week-05-dimensional-modeling-scd", []),
    (MONTH2 / "week-08-batch-pipeline-mission", ["--skip-airflow"]),
]
WITH_AIRFLOW = [
    (MONTH2 / "week-06-airflow-core", []),
    (MONTH2 / "week-07-airflow-advanced", []),
    (MONTH2 / "week-08-batch-pipeline-mission", ["ex4"]),
]


def _check(week, extra):
    args = ["--all", "--solutions"] if not extra or extra[0].startswith("--") else [extra[0], "--solutions"]
    args += [a for a in extra if a.startswith("--")]
    r = run([sys.executable, "exercises/check.py", *args], cwd=week, timeout=900)
    assert r.returncode == 0, r.output[-4000:]
    assert "❌" not in r.output, r.output[-4000:]
    return r


@pytest.mark.parametrize("week,extra", NO_AIRFLOW, ids=[w.name for w, _ in NO_AIRFLOW])
def test_answer_keys_pass(week, extra):
    _check(week, extra)


@pytest.mark.airflow
@pytest.mark.parametrize("week,extra", WITH_AIRFLOW, ids=[f"{w.name}{'-' + e[0] if e else ''}" for w, e in WITH_AIRFLOW])
def test_answer_keys_pass_airflow(week, extra, airflow_home):
    _check(week, extra)


@pytest.mark.parametrize("week", [w for w, _ in NO_AIRFLOW] + [w for w, _ in WITH_AIRFLOW[:2]],
                         ids=lambda w: w.name)
def test_checker_reports_cleanly_on_learner_files(week, request):
    """학습자 작업 상태와 무관하게 채점기가 크래시 없이 PASS/FAIL 을 보고하는지 (exit 0 또는 1)."""
    if "airflow" in week.name:
        request.getfixturevalue("airflow_home")
    for name in ["ex1", "ex2", "ex3"]:
        extra = ["--static-only"] if "week-04" in week.name else []
        r = run([sys.executable, "exercises/check.py", name, *extra], cwd=week, timeout=600)
        assert r.returncode in (0, 1), r.output[-3000:]
        assert "Traceback (most recent call last)" not in r.output, r.output[-3000:]
        assert "PASS" in r.output or "FAIL" in r.output


@pytest.mark.docker
def test_week04_answer_keys_with_docker():
    if not docker_available():
        pytest.skip("Docker 데몬에 연결할 수 없습니다.")
    _check(MONTH1 / "week-04-docker-month1-mission", ["--require-docker"])

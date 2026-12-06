"""
레포 자동 검증 공통 픽스처.

원칙
- 레슨 러너는 레슨 폴더를 임시 디렉토리로 **복사한 뒤** 실행합니다. 러너가 만드는 로그/DB/스테이징 파일이
  레포에 남지 않고, 학습자가 수정한 작업 파일도 건드리지 않습니다.
- Airflow 테스트는 세션당 한 번 임시 AIRFLOW_HOME(sqlite 메타DB)을 만들어 사용합니다.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
MONTH1 = REPO / "month-01-python-sql"
MONTH2 = REPO / "month-02-modeling-airflow"


def run(cmd, cwd, timeout=180, env=None):
    """명령을 실행하고 CompletedProcess 를 반환 (stdout+stderr 를 합쳐 .output 에 저장)."""
    full_env = dict(os.environ, PYTHONIOENCODING="utf-8", **(env or {}))
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=full_env)
    r.output = r.stdout + r.stderr
    return r


def assert_ok(r, *must_contain):
    assert r.returncode == 0, f"exit {r.returncode}\n{r.output[-3000:]}"
    for text in must_contain:
        assert text in r.output, f"출력에 '{text}' 가 없습니다.\n{r.output[-3000:]}"
    # 일부 실습(예: 구조화 로깅)은 예외 트레이스백 출력 자체를 시연하므로 Traceback 문자열은 검사하지 않습니다.


@pytest.fixture
def lesson_copy(tmp_path):
    """레슨 폴더(또는 주차 폴더)를 임시 디렉토리로 복사해 경로를 돌려줍니다."""
    def _copy(src: Path) -> Path:
        dst = tmp_path / src.name
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", ".airflow_home", "*.db"))
        return dst
    return _copy


def docker_available():
    if not shutil.which("docker"):
        return False
    return subprocess.run(["docker", "info"], capture_output=True).returncode == 0


@pytest.fixture(scope="session")
def airflow_home(tmp_path_factory):
    """임시 AIRFLOW_HOME + 메타DB 마이그레이션. airflow 를 import 하기 전에 환경변수를 설정합니다."""
    # airflow 설정은 첫 import 시점에 읽히므로, 환경변수를 먼저 지정한 뒤 import 합니다.
    home = tmp_path_factory.mktemp("airflow_home")
    os.environ.update({
        "AIRFLOW_HOME": str(home),
        "AIRFLOW__CORE__LOAD_EXAMPLES": "False",
        "AIRFLOW__CORE__DAGS_FOLDER": str(home / "dags"),
        "AIRFLOW__LOGGING__BASE_LOG_FOLDER": str(home / "logs"),
    })
    pytest.importorskip("airflow", reason="apache-airflow 가 설치되어 있지 않습니다 (tests/README.md 참고)")
    r = run([sys.executable, "-m", "airflow", "db", "migrate"], cwd=home, timeout=600)
    assert r.returncode == 0, r.output[-3000:]
    return home

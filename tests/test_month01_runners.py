"""
Month 1 레슨 러너 자동 검증 (Weeks 01-04)

각 레벨의 문서화된 러너를 레슨 폴더 복사본에서 실행해 오류 없이 끝까지 도는지 확인합니다.
"""
import re
import shutil
import sys

import pytest
import yaml

from conftest import MONTH1, assert_ok, docker_available, run

W01 = MONTH1 / "week-01-advanced-sql"
W02 = MONTH1 / "week-02-advanced-python"
W03 = MONTH1 / "week-03-linux-bash-git"
W04 = MONTH1 / "week-04-docker-month1-mission"


# ------------------------------------------------------------------ Week 01: SQL (SQLite)
@pytest.mark.parametrize("level", sorted(p.name for p in W01.glob("level-0*")))
def test_week01_sql_runner(level, lesson_copy):
    lesson = lesson_copy(W01 / level)
    r = run([sys.executable, "run.py"], cwd=lesson)
    assert_ok(r, "완료")


# ------------------------------------------------------------------ Week 02: Python
W02_SCRIPTS = sorted(str(p.relative_to(W02)) for p in W02.glob("level-0*/[0-9]*.py"))


@pytest.mark.parametrize("script", W02_SCRIPTS)
def test_week02_python_script(script, lesson_copy):
    week = lesson_copy(W02)
    r = run([sys.executable, script], cwd=week, timeout=240)
    assert_ok(r)


def test_week02_existing_unit_tests(lesson_copy):
    level = lesson_copy(W02 / "level-01-clean-code-typing")
    r = run([sys.executable, "-m", "pytest", "-q", "test_pydantic_schema_validation.py"], cwd=level)
    assert r.returncode == 0, r.output[-3000:]


# ------------------------------------------------------------------ Week 03: Bash
W03_SCRIPTS = sorted(str(p.relative_to(W03)) for p in W03.glob("level-0*/*.sh"))


@pytest.mark.parametrize("script", W03_SCRIPTS)
def test_week03_bash_syntax(script):
    r = run(["bash", "-n", str(W03 / script)], cwd=W03)
    assert r.returncode == 0, r.output


@pytest.mark.parametrize("script", W03_SCRIPTS)
def test_week03_bash_script_runs(script, tmp_path):
    if "01_db_backup_pipeline" in script and not shutil.which("sqlite3"):
        pytest.skip("sqlite3 CLI 가 필요합니다 (apt install sqlite3)")
    r = run(["bash", str(W03 / script)], cwd=tmp_path, env={"TMPDIR": str(tmp_path)}, timeout=120)
    assert_ok(r)
    assert "완료" in r.output or "차단" in r.output, r.output[-2000:]


# ------------------------------------------------------------------ Week 04: Docker (정적 검사)
W04_SHELL = sorted(str(p.relative_to(W04)) for p in W04.rglob("*.sh") if "exercises" not in p.parts)
W04_PY = sorted(str(p.relative_to(W04)) for p in W04.rglob("*.py") if "exercises" not in p.parts)
W04_COMPOSE = sorted(str(p.relative_to(W04)) for p in W04.rglob("docker-compose.yml") if "exercises" not in p.parts)
W04_DOCKERFILES = sorted(str(p.relative_to(W04)) for p in W04.rglob("Dockerfile*") if "exercises" not in p.parts)


@pytest.mark.parametrize("script", W04_SHELL)
def test_week04_shell_syntax(script):
    r = run(["bash", "-n", str(W04 / script)], cwd=W04)
    assert r.returncode == 0, r.output


@pytest.mark.parametrize("path", W04_PY)
def test_week04_python_compiles(path):
    compile((W04 / path).read_text(encoding="utf-8"), path, "exec")


@pytest.mark.parametrize("path", W04_COMPOSE)
def test_week04_compose_is_valid(path):
    doc = yaml.safe_load((W04 / path).read_text(encoding="utf-8"))
    services = doc.get("services") or {}
    assert services, "services 가 비어 있습니다."
    for name, svc in services.items():
        assert "image" in svc or "build" in svc, f"{name}: image 또는 build 가 필요합니다."
        for dep, cond in (svc.get("depends_on") or {}).items() if isinstance(svc.get("depends_on"), dict) else []:
            assert dep in services, f"{name} 이 존재하지 않는 서비스 {dep} 에 의존합니다."
            if isinstance(cond, dict) and cond.get("condition") == "service_healthy":
                assert "healthcheck" in services[dep], f"{dep} 에 healthcheck 가 없는데 service_healthy 를 기다립니다."
        build = svc.get("build")
        if isinstance(build, dict):
            ctx = (W04 / path).parent / build.get("context", ".")
            assert (ctx / build.get("dockerfile", "Dockerfile")).exists(), f"{name}: Dockerfile 을 찾을 수 없습니다."


@pytest.mark.parametrize("path", W04_DOCKERFILES)
def test_week04_dockerfile_basics(path):
    text = (W04 / path).read_text(encoding="utf-8")
    stages = re.findall(r"^FROM\s+(\S+)", text, flags=re.M | re.I)
    assert stages, "FROM 이 없습니다."
    assert all(":" in s or s.lower() in {"scratch"} or re.fullmatch(r"\w+", s) for s in stages)
    ctx = (W04 / path).parent
    for src in re.findall(r"^COPY\s+(?!--from)(?:--\S+\s+)*(\S+)\s+\S+", text, flags=re.M | re.I):
        if src not in {".", "./"}:
            assert any(ctx.glob(src.rstrip("/"))), f"COPY 원본 {src} 가 빌드 컨텍스트에 없습니다."


# ------------------------------------------------------------------ Week 04: Docker (실행, -m docker)
DOCKER_RUNS = [
    "level-01-docker-basics/01_container_lifecycle.sh",
    "level-01-docker-basics/02_dockerfile_build/run.sh",
    "level-01-docker-basics/03_volume_persistence.sh",
    "level-02-dockerfile-optimization/01_multistage_build/run.sh",
    "level-03-compose-orchestration/02_etl_db_pipeline/run.sh",
    "level-04-month1-production-pipeline/03_full_month1_pipeline/run_e2e_pipeline.sh",
]


@pytest.mark.docker
@pytest.mark.parametrize("script", DOCKER_RUNS)
def test_week04_docker_runner(script, lesson_copy):
    if not docker_available():
        pytest.skip("Docker 데몬에 연결할 수 없습니다.")
    week = lesson_copy(W04)
    r = run(["bash", script], cwd=week, timeout=1200)
    assert_ok(r)

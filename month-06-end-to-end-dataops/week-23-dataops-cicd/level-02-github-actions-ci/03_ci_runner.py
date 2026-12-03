#!/usr/bin/env python3
"""
Week 23 - Level 2: CI/CD 러너 (실제 도구 호출)

예전 버전은 test suite 를 import 해서 print 만 했지만, 이 러너는 GitHub Actions 가
수행하는 것과 '동일한' 검사를 로컬에서 실제로 실행합니다:

  1) flake8   : 파이썬 치명적 구문/정의 오류 검사
  2) sqlfluff : models/ 의 실제 .sql 파일 lint
  3) pytest   : 02_ci_test_suite.py 의 실제 단위 테스트 실행

각 단계는 subprocess 로 진짜 도구를 호출하고 실제 exit code 를 취합합니다.
하나라도 실패하면 러너 전체가 실패(exit 1)합니다 -> "로컬에서 통과하면 CI 에서도 통과".

사전 준비:
  pip install -r requirements.txt   (flake8, pytest, sqlfluff)
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEST_SUITE = os.path.join(HERE, "02_ci_test_suite.py")


def run_step(title: str, cmd: list[str]) -> int:
    """CI 단계 하나를 실행하고 실시간 출력 + exit code 를 반환."""
    print("\n" + "=" * 75)
    print(f"▶️  {title}")
    print(f"$ {' '.join(cmd)}")
    print("-" * 75)
    result = subprocess.run(cmd, cwd=HERE)
    status = "✅ PASS" if result.returncode == 0 else f"❌ FAIL (exit={result.returncode})"
    print(f"{status} :: {title}")
    return result.returncode


def main() -> None:
    print("=" * 75)
    print("🚀 [Data Pipeline CI] 로컬에서 GitHub Actions 와 동일한 검사 실제 실행")
    print("=" * 75)

    steps = [
        (
            "1) flake8 - 파이썬 치명적 오류 검사",
            [sys.executable, "-m", "flake8", ".",
             "--count", "--select=E9,F63,F7,F82", "--show-source", "--statistics"],
        ),
        (
            "2) sqlfluff - SQL 모델 lint",
            [sys.executable, "-m", "sqlfluff", "lint", "models/", "--dialect", "postgres"],
        ),
        (
            "3) pytest - 파이프라인 무결성 단위 테스트",
            [sys.executable, "-m", "pytest", TEST_SUITE, "-v", "--import-mode=importlib"],
        ),
    ]

    exit_codes = {title: run_step(title, cmd) for title, cmd in steps}

    print("\n" + "=" * 75)
    print("📋 [CI 요약]")
    for title, code in exit_codes.items():
        print(f"  {'✅' if code == 0 else '❌'} {title} (exit={code})")
    print("=" * 75)

    if any(exit_codes.values()):
        print("❌ CI 실패 ➔ 배포 파이프라인 차단")
        sys.exit(1)

    print("🎉 모든 CI 검증 통과 (All Checks Passed) ➔ 배포 파이프라인 승인!")
    print("🎉 Week 23 - Level 2 실습 완료!")


if __name__ == "__main__":
    main()

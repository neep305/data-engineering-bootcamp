"""
Week 26 공용 모듈: 실제 dbt CLI를 subprocess로 호출하는 헬퍼 (Week 12 Level 2와 같은 방식)
"""
import os
import subprocess
import sys


def run_dbt(project_dir, args, expect_success=True, env=None, quiet=False):
    """dbt 명령을 실행하고 CompletedProcess를 돌려줍니다.

    expect_success=False 이면 '실패해야 정상'인 시나리오(계약 위반 데모 등)로 보고,
    성공해 버리면 오히려 에러를 냅니다.
    """
    cmd = ["dbt"] + list(args) + ["--profiles-dir", str(project_dir), "--no-use-colors"]
    shown = " ".join(cmd).replace(str(project_dir), ".")
    print(f"\n$ {shown}  (cwd={os.path.basename(str(project_dir))})")
    result = subprocess.run(
        cmd, cwd=project_dir, capture_output=True, text=True, env={**os.environ, **(env or {})}
    )
    if not quiet:
        print(result.stdout)
    ok = result.returncode == 0
    if expect_success and not ok:
        print(result.stdout if quiet else "", result.stderr, file=sys.stderr)
        raise SystemExit(f"dbt {' '.join(args)} 실패 (exit {result.returncode})")
    if not expect_success and ok:
        raise SystemExit(f"dbt {' '.join(args)} 가 실패해야 하는데 성공했습니다. 모델/계약을 확인하세요.")
    return result

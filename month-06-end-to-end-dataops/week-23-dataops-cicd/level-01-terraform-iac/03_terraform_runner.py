#!/usr/bin/env python3
"""
Week 23 - Level 1 - 실습 03: Terraform IaC 실전 배포 러너 (LocalStack 대상)

이 스크립트는 예전처럼 가짜 출력을 print 하지 않습니다.
실제 `terraform` CLI 를 subprocess 로 호출하여 LocalStack(로컬 AWS 에뮬레이터)에
S3 버킷 / 버전 관리 / DynamoDB 카탈로그를 진짜로 프로비저닝하고,
boto3 로 LocalStack 에 직접 질의하여 리소스가 실제 생성됐는지 검증합니다.

사전 준비 (README 참고):
  1) LocalStack 실행:  docker run -d --name week23_localstack -p 4566:4566 localstack/localstack:3.8.1
  2) 의존성 설치:      pip install -r requirements.txt   (boto3 필요)
  3) terraform CLI 설치 (brew install terraform 또는 HashiCorp 릴리스)

사용법:
  python 03_terraform_runner.py            # init + plan + apply + 검증
  python 03_terraform_runner.py --destroy  # 생성한 리소스 전체 삭제(teardown)

환경변수:
  LOCALSTACK_ENDPOINT   기본값 http://localhost:4566 (포트 충돌 시 override)
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENDPOINT = os.environ.get("LOCALSTACK_ENDPOINT", "http://localhost:4566")
REGION = "us-east-1"

# LocalStack 은 더미 자격증명이면 충분합니다.
TF_ENV = {
    **os.environ,
    "AWS_ACCESS_KEY_ID": "test",
    "AWS_SECRET_ACCESS_KEY": "test",
    "AWS_DEFAULT_REGION": REGION,
    "TF_IN_AUTOMATION": "1",
}


def find_terraform() -> str:
    """PATH 또는 ~/.local/bin 에서 terraform 바이너리를 찾습니다."""
    tf = shutil.which("terraform")
    if tf:
        return tf
    fallback = os.path.expanduser("~/.local/bin/terraform")
    if os.path.exists(fallback):
        return fallback
    print("❌ terraform CLI 를 찾을 수 없습니다. `brew install terraform` 후 다시 실행하세요.")
    sys.exit(1)


def check_localstack() -> None:
    """LocalStack health 엔드포인트가 응답하는지 확인합니다."""
    import urllib.request

    health = ENDPOINT.rstrip("/") + "/_localstack/health"
    try:
        with urllib.request.urlopen(health, timeout=5) as resp:
            if resp.status == 200:
                print(f"✅ LocalStack 연결 확인: {ENDPOINT}")
                return
    except Exception as exc:  # noqa: BLE001
        print(f"❌ LocalStack({ENDPOINT}) 에 연결할 수 없습니다: {exc}")
        print("   먼저 docker 로 LocalStack 컨테이너를 실행하세요 (README 참고).")
        sys.exit(1)


def run_terraform(tf: str, *args: str) -> None:
    """terraform 명령을 실행하고 실시간 출력을 그대로 보여줍니다. 실패 시 종료."""
    cmd = [tf, *args, f"-var=localstack_endpoint={ENDPOINT}"]
    printable = " ".join([os.path.basename(tf), *args])
    print(f"\n$ {printable} -var=localstack_endpoint={ENDPOINT}")
    print("-" * 75)
    result = subprocess.run(cmd, cwd=HERE, env=TF_ENV)
    if result.returncode != 0:
        print(f"❌ 명령 실패 (exit={result.returncode}): {printable}")
        sys.exit(result.returncode)


def verify_with_boto3() -> None:
    """boto3 로 LocalStack 에 직접 질의하여 리소스가 실제 생성됐는지 검증합니다."""
    try:
        import boto3
    except ImportError:
        print("⚠️ boto3 미설치로 검증 단계를 건너뜁니다. `pip install -r requirements.txt`")
        return

    print("\n" + "=" * 75)
    print("🔎 [검증] boto3 로 LocalStack 에 직접 질의하여 실제 생성 여부 확인")
    print("=" * 75)

    s3 = boto3.client(
        "s3", endpoint_url=ENDPOINT,
        aws_access_key_id="test", aws_secret_access_key="test", region_name=REGION,
    )
    ddb = boto3.client(
        "dynamodb", endpoint_url=ENDPOINT,
        aws_access_key_id="test", aws_secret_access_key="test", region_name=REGION,
    )

    buckets = [b["Name"] for b in s3.list_buckets().get("Buckets", [])]
    print(f"  • S3 버킷: {buckets}")

    raw = "prod-lakehouse-raw-zone"
    ok = True
    if raw in buckets:
        ver = s3.get_bucket_versioning(Bucket=raw).get("Status")
        mark = "✅" if ver == "Enabled" else "❌"
        print(f"  • {raw} Versioning 상태: {ver} {mark}")
        ok = ok and ver == "Enabled"
    else:
        print(f"  • ❌ {raw} 버킷이 존재하지 않습니다.")
        ok = False

    tables = ddb.list_tables().get("TableNames", [])
    print(f"  • DynamoDB 카탈로그 테이블: {tables}")
    ok = ok and "prod_analytics_catalog" in tables

    print("-" * 75)
    if ok:
        print("🎉 검증 성공: Terraform 이 선언한 리소스가 LocalStack 에 실제로 존재합니다.")
    else:
        print("❌ 검증 실패: 일부 리소스가 확인되지 않았습니다.")
        sys.exit(1)


def main() -> None:
    destroy = "--destroy" in sys.argv
    tf = find_terraform()
    check_localstack()

    print("=" * 75)
    if destroy:
        print("🗑️  [Terraform Destroy] 데이터 레이크하우스 리소스 teardown")
    else:
        print("🚀 [Terraform IaC] 데이터 레이크하우스 클라우드 리소스 실제 프로비저닝")
    print("=" * 75)

    run_terraform(tf, "init", "-no-color", "-input=false")

    if destroy:
        run_terraform(tf, "destroy", "-no-color", "-auto-approve", "-input=false")
        print("\n✅ [Destroy Complete] 모든 리소스가 삭제되었습니다.")
    else:
        run_terraform(tf, "plan", "-no-color", "-input=false")
        run_terraform(tf, "apply", "-no-color", "-auto-approve", "-input=false")
        verify_with_boto3()

    print("\n🎉 Level 1 - 03 실습 완료!")


if __name__ == "__main__":
    main()

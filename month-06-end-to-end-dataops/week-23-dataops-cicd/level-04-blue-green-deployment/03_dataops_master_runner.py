#!/usr/bin/env python3
"""
Week 23 - Level 4 - 실습 03: DataOps, CI/CD & IaC 전체 실습 마스터 러너
"""
import subprocess
import sys
import os

def run_task(path, title):
    print("\n" + "=" * 75)
    print(f"🚀 [실행 검증] {title}")
    print("=" * 75)
    result = subprocess.run([sys.executable, path], capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print(f"⚠️ Stderr: {result.stderr}")
    return result.returncode == 0

def main():
    base_dir = os.path.dirname(os.path.dirname(__file__))
    tasks = [
        ("level-01-terraform-iac/03_terraform_runner.py", "Level 1-03: Terraform Apply (LocalStack, 실제 배포)"),
        ("level-02-github-actions-ci/02_ci_test_suite.py", "Level 2-02: GitHub Actions CI Test Suite"),
        ("level-03-observability-alerts/01_observability_metrics_collector.py", "Level 3-01: Data Observability Metrics"),
        ("level-03-observability-alerts/02_alert_router_pagerduty.py", "Level 3-02: PagerDuty / Slack Alert Router"),
        ("level-04-blue-green-deployment/01_blue_green_deployment_manager.py", "Level 4-01: Blue-Green View Swap"),
        ("level-04-blue-green-deployment/02_rollback_engine.py", "Level 4-02: Instant Rollback Engine")
    ]

    success = 0
    for rel_path, title in tasks:
        full_path = os.path.join(base_dir, rel_path)
        if run_task(full_path, title):
            success += 1

    print("\n" + "=" * 75)
    print(f"🏁 Week 23 DataOps & CI/CD 전체 실습 검증 완료: {success}/{len(tasks)} 성공")
    print("=" * 75)

if __name__ == "__main__":
    main()

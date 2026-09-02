#!/usr/bin/env python3
"""
Week 23 - Level 1 - 실습 03: Terraform Plan & Apply 선언형 인프라 시뮬레이터
"""
def simulate_terraform_plan():
    print("=" * 75)
    print("🚀 [Terraform IaC Plan] 데이터 레이크하우스 클라우드 리소스 생성 계획")
    print("=" * 75)

    resources = [
        ("aws_s3_bucket.lakehouse_raw", "+ create", "s3://prod-lakehouse-raw-zone"),
        ("aws_s3_bucket.lakehouse_curated", "+ create", "s3://prod-lakehouse-curated-zone"),
        ("aws_glue_catalog_database.lakehouse_catalog", "+ create", "prod_analytics_catalog")
    ]

    for res, action, target in resources:
        print(f"  {action:<10} {res:<45} ➔ {target}")

    print("-" * 75)
    print("📋 Plan: 3 to add, 0 to change, 0 to destroy.")
    print("✅ [Apply Complete] 인프라가 선언된 상태(Declarative State)와 100% 일치하게 프로비저닝됨.")

def main():
    simulate_terraform_plan()
    print("\n🎉 Level 1 - 03 실습 완료!")

if __name__ == "__main__":
    main()

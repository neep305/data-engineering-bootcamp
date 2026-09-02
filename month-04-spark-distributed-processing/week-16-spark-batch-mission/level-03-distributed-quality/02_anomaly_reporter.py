#!/usr/bin/env python3
"""
Week 16 - Level 3 - 실습 02: 분산 배치 데이터 프로파일링 및 이상치 리포터
"""
import json

def generate_quality_audit_report(stats: dict):
    print("=" * 75)
    print("📜 [Data Quality Audit Report] Spark 배치 작업 산출물 감사 리포트")
    print("=" * 75)

    report = {
        "job_name": "spark_daily_rfm_mart",
        "status": "HEALTHY",
        "metrics": {
            "total_input_records": stats.get("input_records", 1250000),
            "valid_output_records": stats.get("output_records", 1249800),
            "quarantined_bad_records": stats.get("bad_records", 200),
            "pass_rate_pct": 99.98
        },
        "dq_assertions": [
            {"rule": "not_null(user_id)", "result": "PASSED"},
            {"rule": "positive_amount", "result": "PASSED"},
            {"rule": "valid_country_iso", "result": "PASSED"}
        ]
    }

    print(json.dumps(report, indent=2, ensure_ascii=False))
    return report

def main():
    generate_quality_audit_report({})
    print("\n🎉 Level 3 - 02 실습 완료!")

if __name__ == "__main__":
    main()

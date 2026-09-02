#!/usr/bin/env python3
"""
Week 07 - Level 1 - 실습 03: Airflow TriggerRule (all_success, all_done, none_failed_min_one_success)
"""
def explain_trigger_rules():
    rules = {
        "all_success": "기본값: 상위 모든 부모 태스크가 SUCCESS여야 실행",
        "all_failed": "상위 모든 부모 태스크가 FAILED여야 실행 (장애 복구 전용)",
        "all_done": "상위 태스크 성공/실패/스킵 여부와 상관없이 모두 완료되면 무조건 실행 (임시 자원 정리/로그 수집용)",
        "one_success": "상위 태스크 중 최소 1개라도 성공하면 즉시 실행",
        "none_failed_min_one_success": "BranchPythonOperator 이후 합류(Join) 지점에서 스킵된 상위 태스크가 있어도 정상 실행"
    }

    print("=" * 75)
    print("🚀 [TriggerRule Matrix] 상위 태스크 상태에 따른 실행 규칙 매트릭스")
    print("=" * 75)
    for rule, desc in rules.items():
        print(f"📌 {rule:<28} ➔ {desc}")

    print("\n💡 실무 팁: Branching을 사용한 뒤 합류하는 태스크에는 반드시")
    print("   trigger_rule='none_failed_min_one_success'를 지정해야 downstream 태스크가 스킵되지 않습니다.")
    print("🎉 Level 1 - 03 실습 완료!")

if __name__ == "__main__":
    explain_trigger_rules()

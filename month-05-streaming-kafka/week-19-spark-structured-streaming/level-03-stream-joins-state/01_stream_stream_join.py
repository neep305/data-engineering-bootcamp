#!/usr/bin/env python3
"""
Week 19 - Level 3 - 실습 01: Stream-Stream Join (시간 범위 워터마크 조인)
"""
def explain_stream_stream_join():
    print("=" * 75)
    print("🚀 [Stream-Stream Join] 클릭 스트림과 결제 스트림 간의 실시간 매칭")
    print("=" * 75)

    code_spec = """
    # 클릭 후 1시간 이내에 발생한 결제만 매칭 (시간 범위 제약 조건 필수!)
    impressions.withWatermark('imp_time', '2 hours') \\
      .join(
          clicks.withWatermark('click_time', '3 hours'),
          expr(\"\"\"
              imp_id = click_imp_id AND
              click_time >= imp_time AND
              click_time <= imp_time + interval 1 hour
          \"\"\"),
          joinType='inner'
      )
    """
    print(code_spec)
    print("-" * 75)
    print("💡 스트림-스트림 조인의 핵심 원리:")
    print("  1. 양쪽 스트림 모두에 `withWatermark()`가 지정되어야만 과거 상태(State)가 무한 증식하지 않고 자동 만료 정리됨")
    print("  2. `interval 1 hour`와 같은 시간 범위 제약(Time Range Condition)이 필수적임")

def main():
    explain_stream_stream_join()
    print("\n🎉 Level 3 - 01 실습 완료!")

if __name__ == "__main__":
    main()

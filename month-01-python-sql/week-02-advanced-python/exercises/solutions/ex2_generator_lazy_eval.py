#!/usr/bin/env python3
"""
Level 2 - 실습 01: Generator (yield)를 활용한 대규모 데이터 지연 평가 및 파이프라인 체이닝

[Week 02 Exercise 2 정답] 50,000원 초과 이상 거래를 제외하는 filter_anomaly_amounts 단계 추가
"""
from typing import Generator, Dict, Any

def generate_raw_event_stream(total_count: int = 100000) -> Generator[Dict[str, Any], None, None]:
    """10만 건의 원시 이벤트 데이터를 메모리에 한꺼번에 적재하지 않고 스트림으로 방출"""
    for i in range(1, total_count + 1):
        yield {
            "event_id": i,
            "user_id": f"U_{i % 500}",
            "amount": (i * 100) % 70000,
            "status": "SUCCESS" if i % 10 != 0 else "FAILED"
        }

def filter_successful_events(events: Generator[Dict[str, Any], None, None]) -> Generator[Dict[str, Any], None, None]:
    """성공 이벤트만 필터링하는 파이프라인 단계"""
    for event in events:
        if event["status"] == "SUCCESS":
            yield event

ANOMALY_AMOUNT_THRESHOLD = 50_000

def filter_anomaly_amounts(events: Generator[Dict[str, Any], None, None],
                           threshold: int = ANOMALY_AMOUNT_THRESHOLD) -> Generator[Dict[str, Any], None, None]:
    """50,000원 초과 이상 거래를 제외하는 파이프라인 단계 (한 건씩 지연 평가)"""
    for event in events:
        if event["amount"] <= threshold:
            yield event

def apply_tax_calculation(events: Generator[Dict[str, Any], None, None]) -> Generator[Dict[str, Any], None, None]:
    """부가세(10%) 계산 및 형변환 파이프라인 단계"""
    for event in events:
        event["net_amount"] = round(event["amount"] / 1.1, 2)
        event["vat"] = round(event["amount"] - event["net_amount"], 2)
        yield event

def main():
    print("=" * 65)
    print("🚀 [Generator Chaining] 10만 건 스트리밍 데이터 파이프라인")
    print("=" * 65)

    # 1. 제너레이터 체인 구축 (이 시점에는 연산이 실행되지 않고 즉시 반환됨)
    raw_stream = generate_raw_event_stream(total_count=100000)
    filtered_stream = filter_successful_events(raw_stream)
    normal_stream = filter_anomaly_amounts(filtered_stream)
    processed_stream = apply_tax_calculation(normal_stream)

    print("⚡ 제너레이터 파이프라인 생성 완료 (메모리 점유율: 수 KB 미만 유지)")

    # 2. 스트림 소비 및 실시간 통계 집계
    processed_count = 0
    total_revenue = 0.0

    for idx, item in enumerate(processed_stream):
        processed_count += 1
        total_revenue += item["amount"]
        if idx < 3:
            print(f"  • 샘플 레코드 #{idx+1}: {item}")

    print(f"\n📊 최종 집계 완료:")
    print(f"  - 처리된 유효 이벤트 수: {processed_count:,}건")
    print(f"  - 총 매출 합계        : {total_revenue:,.0f}원")
    print("\n🎉 Level 2 - 01 실습 완료!")

if __name__ == "__main__":
    main()

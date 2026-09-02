#!/usr/bin/env python3
"""
Week 17 - Level 1 - 실습 02: 메시지 전달 보장 시맨틱스 (At-Least-Once, At-Most-Once, Exactly-Once)
"""
def explain_delivery_semantics():
    print("=" * 75)
    print("🚀 [Kafka Delivery Semantics] 3대 메시지 전달 보장 수준")
    print("=" * 75)

    semantics = [
        ("1. At-Most-Once (최대 1회)", "enable.auto.commit=true (메시지 처리 전 오프셋 먼저 커밋)", "처리 중 장애 시 메시지 유실(Loss) 발생 가능, 중복은 없음 (로그 수집 등 유실 용인 환경)"),
        ("2. At-Least-Once (최소 1회)", "수동 커밋: 비즈니스 처리 완료 후 commitSync() 호출", "메시지 유실 없음, 단 장애 재시작 시 일부 중복(Duplicate) 발생 가능 (표준 ETL 권장)"),
        ("3. Exactly-Once (정확히 1회)", "Idempotent Producer + Kafka 트랜잭션 + 원자적 커밋", "유실과 중복이 모두 0건인 금융/결제급 최상위 정합성 보장")
    ]

    for name, config, desc in semantics:
        print(f"✨ [{name}]")
        print(f"   설정: {config}")
        print(f"   특징: {desc}\n")

def main():
    explain_delivery_semantics()
    print("🎉 Level 1 - 02 실습 완료!")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Week 18 - Level 3 - 실습 02: Transactional Producer/Consumer (Read-Process-Write Exactly-Once)
"""
def explain_kafka_transactions():
    print("=" * 75)
    print("🚀 [Kafka Transactions] Read-Process-Write 원자적 트랜잭션 흐름")
    print("=" * 75)

    steps = [
        ("1. producer.init_transactions()", "트랜잭션 코디네이터 브로커와 연결 및 Transactional ID 등록"),
        ("2. producer.begin_transaction()", "신규 원자적 트랜잭션 시작"),
        ("3. producer.send(target_topic, transformed_data)", "가공된 결과 메시지를 타겟 토픽에 기록 (Uncommitted 상태)"),
        ("4. producer.send_offsets_to_transaction(offsets, group_id)", "입력 토픽의 컨슘 오프셋을 트랜잭션 내부에 함께 묶음"),
        ("5. producer.commit_transaction()", "메시지 출력과 오프셋 커밋을 한 번에 원자적으로 커밋! (All-or-Nothing)")
    ]

    for s, desc in steps:
        print(f"⚙️ {s:<55} ➔ {desc}")

    print("\n💡 다운스트림 컨슈머 설정:")
    print("   isolation.level = 'read_committed' (커밋된 트랜잭션 메시지만 읽고 미커밋/롤백 메시지는 스킵)")

def main():
    explain_kafka_transactions()
    print("\n🎉 Level 3 - 02 실습 완료!")

if __name__ == "__main__":
    main()

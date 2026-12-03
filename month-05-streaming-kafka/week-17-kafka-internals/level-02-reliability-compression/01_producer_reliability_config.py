#!/usr/bin/env python3
"""
Week 17 - Level 2 - 실습 01: acks=all 및 min.insync.replicas=2 무유실 설정

실제 브로커에서 min.insync.replicas 설정의 효과를 재현합니다.
  • w17.reliable-min2 : min.insync.replicas=2 (RF=1) → acks=all 생산 시
    동기화 복제본이 2개 미만이므로 브로커가 NOT_ENOUGH_REPLICAS 로 거부
  • w17.reliable-ok   : min.insync.replicas=1 (RF=1) → acks=all 생산 성공

⚠️ 단일 브로커 랩이므로 RF=1 입니다. min.insync.replicas=2 를 만족할 수 없어
   '실제' NOT_ENOUGH_REPLICAS 에러가 발생하고, 이것이 곧 무유실 방어선의 교훈입니다.
   (프로덕션에서는 RF=3 + min.insync.replicas=2 로 브로커 1대 장애를 견딥니다.)
"""
import os
import sys

from confluent_kafka import Producer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from w17_common import get_admin, recreate_topic  # noqa: E402

TOPIC_MIN2 = "w17.reliable-min2"
TOPIC_OK = "w17.reliable-ok"


def try_produce_acks_all(topic: str) -> tuple[bool, str]:
    """acks=all 로 1건 생산 후 flush. (성공여부, 에러명) 반환."""
    result = {"err": None, "ok": False}

    def on_delivery(err, msg):
        if err is None:
            result["ok"] = True
        else:
            result["err"] = err

    producer = Producer(
        {
            "bootstrap.servers": "localhost:9092",
            "acks": "all",
            "retries": 0,
            "message.timeout.ms": 8000,
        }
    )
    producer.produce(topic, key="k1", value="zero-loss-test", callback=on_delivery)
    producer.flush(15)

    if result["ok"]:
        return True, ""
    err = result["err"]
    return False, (err.name() if err is not None else "UNKNOWN")


def main():
    print("=" * 75)
    print("🚀 [Kafka Zero Data Loss] acks=all + min.insync.replicas 실증")
    print("=" * 75)

    admin = get_admin()

    # 1) min.insync.replicas=2 (RF=1) → 반드시 실패해야 함
    recreate_topic(
        admin,
        TOPIC_MIN2,
        num_partitions=1,
        config={"min.insync.replicas": "2"},
        replication_factor=1,
    )
    print(f"🪣 '{TOPIC_MIN2}' 생성 (min.insync.replicas=2, RF=1)")
    ok_fail, err_name = try_produce_acks_all(TOPIC_MIN2)
    print(f"   ➔ acks=all 생산 결과: 성공={ok_fail}, 에러={err_name}")
    assert ok_fail is False, "min.insync.replicas=2 & RF=1 에서는 실패해야 함"
    print(f"   💥 [교훈] ISR 이 요구치(2)에 미달 → 브로커가 '{err_name}' 로 쓰기를 거부")
    print("      → acks=all 은 '충분한 복제본이 확인될 때까지' 성공 ACK 를 주지 않습니다.")

    # 2) min.insync.replicas=1 (RF=1) → 성공해야 함
    recreate_topic(
        admin,
        TOPIC_OK,
        num_partitions=1,
        config={"min.insync.replicas": "1"},
        replication_factor=1,
    )
    print(f"\n🪣 '{TOPIC_OK}' 생성 (min.insync.replicas=1, RF=1)")
    ok_success, err_name2 = try_produce_acks_all(TOPIC_OK)
    print(f"   ➔ acks=all 생산 결과: 성공={ok_success}, 에러={err_name2 or '없음'}")
    assert ok_success is True, "min.insync.replicas=1 에서는 성공해야 함"
    print("   ✅ ISR 요구치(1)를 Leader 단독으로 충족 → 정상 커밋")

    assert ok_fail is False and ok_success is True
    print("\n✅ 자체 검증 통과: min2 토픽=실패, ok 토픽=성공")

    print("\n💡 무유실 황금 설정(프로덕션): acks=all + RF=3 + min.insync.replicas=2")
    print("   → Leader 외 최소 1대 Follower 가 기록을 마쳐야 ACK. 브로커 1대 장애에도 무유실.")
    print("🎉 Level 2 - 01 실습 완료!")


if __name__ == "__main__":
    main()

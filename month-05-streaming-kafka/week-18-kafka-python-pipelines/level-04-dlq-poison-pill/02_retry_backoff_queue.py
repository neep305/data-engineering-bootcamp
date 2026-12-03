#!/usr/bin/env python3
"""
Week 18 - Level 4 - 실습 02: 지수 백오프(5s, 30s) 재시도 토픽 계층 구조

일시적(transient) 실패 메시지를 메인 파티션에서 블로킹하지 않고 단계별 재시도 토픽으로
위임한다: w18.retry.5s ➔ w18.retry.30s ➔ 최종 w18.dlq. 각 메시지는 retry-count 헤더를
달고 다음 티어로 라우팅된다. (실무 대기 시간은 5초/30초지만, 랩 실행 시간을 위해
실제 sleep 은 1초/2초로 단축하고 토픽/헤더 이름은 5s/30s 로 유지한다.)
"""
import json
import time

from confluent_kafka import Producer, Consumer, KafkaException, KafkaError
from confluent_kafka.admin import AdminClient, NewTopic

BROKER = "localhost:9092"
MAIN_TOPIC = "w18.retry.main"
DLQ_TOPIC = "w18.dlq"
# (토픽, 재시도 차수, 실무 백오프 라벨, 랩 단축 sleep 초)
TIERS = [
    ("w18.retry.5s", 1, "5s", 1.0),
    ("w18.retry.30s", 2, "30s", 2.0),
]
ALL_TOPICS = [MAIN_TOPIC, DLQ_TOPIC] + [t[0] for t in TIERS]


def recreate_topic(name, num_partitions=1):
    admin = AdminClient({"bootstrap.servers": BROKER})
    if name in admin.list_topics(timeout=10).topics:
        for _, f in admin.delete_topics([name], operation_timeout=30).items():
            try:
                f.result()
            except KafkaException:
                pass
        for _ in range(30):
            if name not in admin.list_topics(timeout=10).topics:
                break
            time.sleep(0.5)
    for _ in range(30):
        fs = admin.create_topics([NewTopic(name, num_partitions, 1)])
        try:
            fs[name].result()
            return
        except KafkaException as e:
            if e.args[0].code() == KafkaError.TOPIC_ALREADY_EXISTS:
                time.sleep(0.5)
                continue
            raise


def process(msg_id, attempt):
    """비즈니스 처리 시뮬레이션. flaky 는 2번째 시도에 성공, poison 은 항상 실패."""
    if msg_id == "M-flaky":
        return attempt >= 2   # 1차 실패, 2차 성공
    if msg_id == "M-poison":
        return False          # 영구 실패
    return True


def route(producer, topic, msg_id, retry_count):
    producer.produce(topic, key=msg_id.encode(),
                     value=json.dumps({"id": msg_id}).encode(),
                     headers=[("retry-count", str(retry_count).encode())])
    producer.flush(10)


def drain(topic, group):
    """해당 티어 토픽의 현재 메시지를 모두 읽어 (msg_id, retry_count) 리스트로 반환."""
    c = Consumer({
        "bootstrap.servers": BROKER,
        "group.id": group,
        "enable.auto.commit": True,
        "auto.offset.reset": "earliest",
    })
    c.subscribe([topic])
    out = []
    idle = 0
    try:
        while idle < 8:
            msgs = c.consume(num_messages=100, timeout=0.5)
            if not msgs:
                idle += 1
                continue
            idle = 0
            for m in msgs:
                if m.error():
                    raise KafkaException(m.error())
                rc = int(dict(m.headers() or {}).get("retry-count", b"0"))
                out.append((json.loads(m.value())["id"], rc))
    finally:
        c.close()
    return out


def run():
    print("=" * 75)
    print("🚀 [Retry Topic Pattern] 지수 백오프(5s, 30s) 단계별 재시도 큐")
    print("=" * 75)

    for t in ALL_TOPICS:
        recreate_topic(t)

    print("📌 토픽 계층: w18.retry.main ➔ w18.retry.5s ➔ w18.retry.30s ➔ w18.dlq")
    print("💡 실무 백오프는 5초/30초 (랩에서는 1초/2초로 단축 실행)")

    producer = Producer({"bootstrap.servers": BROKER})
    success = []
    dead = []

    # 메인 토픽 시드: flaky(재시도 후 성공) + poison(영구 실패)
    route(producer, MAIN_TOPIC, "M-flaky", 0)
    route(producer, MAIN_TOPIC, "M-poison", 0)

    # ---- 1차: 메인 토픽 처리 (attempt=1) ----
    for msg_id, rc in drain(MAIN_TOPIC, "w18-retry-main-grp"):
        if process(msg_id, attempt=1):
            success.append(msg_id)
            print(f"  🟢 [main] {msg_id} 1차 성공")
        else:
            route(producer, TIERS[0][0], msg_id, retry_count=TIERS[0][1])
            print(f"  ↩️  [main] {msg_id} 1차 실패 ➔ {TIERS[0][0]} (retry-count=1)")

    # ---- 재시도 티어 순회 ----
    for idx, (topic, tier_rc, label, lab_sleep) in enumerate(TIERS):
        print(f"⏳ [{topic}] 백오프 대기 (실무 {label}, 랩 {lab_sleep}s) ...")
        time.sleep(lab_sleep)
        for msg_id, rc in drain(topic, f"w18-retry-{label}-grp"):
            attempt = rc + 1
            if process(msg_id, attempt=attempt):
                success.append(msg_id)
                print(f"  🟢 [{topic}] {msg_id} {attempt}차 성공")
            elif idx + 1 < len(TIERS):
                nxt = TIERS[idx + 1]
                route(producer, nxt[0], msg_id, retry_count=nxt[1])
                print(f"  ↩️  [{topic}] {msg_id} {attempt}차 실패 ➔ {nxt[0]}")
            else:
                route(producer, DLQ_TOPIC, msg_id, retry_count=rc)
                dead.append(msg_id)
                print(f"  💀 [{topic}] {msg_id} 최종 실패 ➔ {DLQ_TOPIC}")

    # ---- 검증: DLQ 되읽기 ----
    dlq_ids = [mid for mid, _ in drain(DLQ_TOPIC, "w18-dlq-reader-grp")]

    print("-" * 75)
    print(f"✅ 성공: {success} / DLQ 최종: {dlq_ids}")

    assert "M-flaky" in success, "flaky 메시지가 재시도 후 성공하지 못함"
    assert "M-poison" in dlq_ids, "poison 메시지가 DLQ 에 안착하지 못함"
    assert "M-poison" not in success, "poison 이 성공으로 잘못 분류됨"
    print("🔎 [검증] flaky ➔ 2차 성공 & poison ➔ w18.dlq 안착 ✔")


def main():
    run()
    print("\n🎉 Level 4 - 02 실습 완료!")


if __name__ == "__main__":
    main()

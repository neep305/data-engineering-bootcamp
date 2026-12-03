#!/usr/bin/env python3
"""Week 20 - Level 1: 실시간 이벤트 생성 & 헬스체크 통합 러너

전제: level-04-production-e2e/docker-compose.yml 의 Kafka 브로커(localhost:9092)가 떠 있어야 함.
"""
import os
import sys


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, script_dir)

    gen = __import__("01_clickstream_event_generator")
    chk = __import__("02_producer_health_checker")

    print("\n########## [1/2] 헬스체크 (브로커/토픽/스키마) ##########\n")
    chk.check_broker_and_topic(gen.BOOTSTRAP, gen.TOPIC)
    chk.check_probe_delivery(gen.BOOTSTRAP, gen.TOPIC)

    print("\n########## [2/2] 실시간 이벤트 생성 → Kafka ##########\n")
    stats = gen.produce_clickstream_events(500)

    assert stats["generated"] == stats["delivered"], "produced != delivered"
    print("\n🎉 Week 20 - Level 1 실습 완료!")


if __name__ == "__main__":
    main()

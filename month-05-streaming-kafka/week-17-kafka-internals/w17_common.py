#!/usr/bin/env python3
"""
Week 17 공용 헬퍼: 실제 Kafka 브로커(localhost:9092)에 대한
AdminClient 토픽 관리 유틸리티 모음.

이 모듈은 각 실습 스크립트에서 import 하여 사용합니다.
모든 토픽/컨슈머 그룹은 다른 주차와 충돌하지 않도록 접두사
(topic: "w17.", group: "w17-")를 사용합니다.
"""
import time

from confluent_kafka import KafkaError, KafkaException
from confluent_kafka.admin import AdminClient, NewTopic

BOOTSTRAP = "localhost:9092"


def get_admin(bootstrap: str = BOOTSTRAP) -> AdminClient:
    """단일 브로커에 연결된 AdminClient 반환."""
    return AdminClient({"bootstrap.servers": bootstrap})


def topic_exists(admin: AdminClient, name: str) -> bool:
    md = admin.list_topics(timeout=10)
    return name in md.topics


def delete_topic(admin: AdminClient, name: str) -> None:
    """토픽이 존재하면 삭제하고, 메타데이터에서 사라질 때까지 대기."""
    if not topic_exists(admin, name):
        return
    futures = admin.delete_topics([name], operation_timeout=30)
    for _, fut in futures.items():
        try:
            fut.result()
        except Exception:
            pass
    for _ in range(40):
        if not topic_exists(admin, name):
            return
        time.sleep(0.5)


def create_topic(
    admin: AdminClient,
    name: str,
    num_partitions: int = 1,
    config: dict | None = None,
    replication_factor: int = 1,
) -> None:
    """토픽을 생성(멱등). 이미 존재하면 무시. 생성 후 메타데이터 반영까지 대기.

    단일 브로커 랩이므로 replication_factor 는 항상 1 이어야 합니다.
    """
    new_topic = NewTopic(
        name,
        num_partitions=num_partitions,
        replication_factor=replication_factor,
        config=config or {},
    )
    futures = admin.create_topics([new_topic])
    for _, fut in futures.items():
        try:
            fut.result()
        except KafkaException as exc:
            if exc.args[0].code() != KafkaError.TOPIC_ALREADY_EXISTS:
                raise
    for _ in range(40):
        if topic_exists(admin, name):
            return
        time.sleep(0.5)


def recreate_topic(
    admin: AdminClient,
    name: str,
    num_partitions: int = 1,
    config: dict | None = None,
    replication_factor: int = 1,
) -> None:
    """토픽을 삭제 후 재생성하여 항상 깨끗한 상태에서 실습을 시작.

    실습 반복 실행 시 오프셋/메시지 누적으로 인한 비결정성을 제거합니다.
    """
    delete_topic(admin, name)
    create_topic(admin, name, num_partitions, config, replication_factor)

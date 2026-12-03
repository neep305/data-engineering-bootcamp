#!/usr/bin/env python3
"""
Week 19 공용 헬퍼: 실제 Kafka 브로커 시딩 + 실제 Spark Structured Streaming 세션 빌더.

- 모든 실습 스크립트는 이 모듈을 import 하여 REAL Kafka(localhost:9092) 로부터
  REAL pyspark Structured Streaming 으로 데이터를 읽습니다. (Mock 없음)
- confluent-kafka 프로듀서로 토픽을 먼저 '시딩'한 뒤, availableNow 트리거로
  경계가 있는(bounded) 스트리밍 쿼리를 돌려 결정론적으로 검증합니다.
"""
import json
import os
import shutil
import time

# --- Java 17 (JBR) 자동 지정: 러너/서브프로세스에서도 동일하게 동작하도록 보장 ---
_JBR17 = "/Users/jason/Library/Java/JavaVirtualMachines/jbr-17.0.7/Contents/Home"
if not os.environ.get("JAVA_HOME") and os.path.isdir(_JBR17):
    os.environ["JAVA_HOME"] = _JBR17

KAFKA_BOOTSTRAP = "localhost:9092"
KAFKA_PKG = "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1"


# ---------------------------------------------------------------------------
# Kafka 시딩 헬퍼 (confluent-kafka)
# ---------------------------------------------------------------------------
def recreate_topic(topic: str, num_partitions: int = 1):
    """재현성을 위해 토픽을 삭제 후 재생성한다(리런 시 결정론적 결과 보장)."""
    from confluent_kafka.admin import AdminClient, NewTopic

    admin = AdminClient({"bootstrap.servers": KAFKA_BOOTSTRAP})
    existing = admin.list_topics(timeout=10).topics
    if topic in existing:
        for _, fut in admin.delete_topics([topic], operation_timeout=30).items():
            try:
                fut.result()
            except Exception:
                pass
        for _ in range(30):
            if topic not in admin.list_topics(timeout=10).topics:
                break
            time.sleep(1)

    for _, fut in admin.create_topics(
        [NewTopic(topic, num_partitions=num_partitions, replication_factor=1)]
    ).items():
        try:
            fut.result()
        except Exception as e:
            if "already exists" not in str(e).lower():
                raise
    for _ in range(30):
        if topic in admin.list_topics(timeout=10).topics:
            break
        time.sleep(1)


def produce_json(topic: str, records: list, key_field: str = None):
    """records(list[dict])를 JSON 으로 직렬화하여 Kafka 토픽에 적재한다."""
    from confluent_kafka import Producer

    p = Producer({"bootstrap.servers": KAFKA_BOOTSTRAP})
    for r in records:
        key = None
        if key_field is not None and r.get(key_field) is not None:
            key = str(r[key_field]).encode()
        p.produce(topic, value=json.dumps(r).encode("utf-8"), key=key)
    p.flush(20)


def seed_topic(topic: str, records: list, key_field: str = None, num_partitions: int = 1):
    """토픽 재생성 + 시딩을 한 번에 수행."""
    recreate_topic(topic, num_partitions=num_partitions)
    produce_json(topic, records, key_field=key_field)
    print(f"🌱 [Kafka Seed] '{topic}' 토픽에 {len(records)}건 시딩 완료 (partitions={num_partitions})")


# ---------------------------------------------------------------------------
# Spark 세션 빌더 (모든 세션에 Kafka 커넥터 패키지 주입)
# ---------------------------------------------------------------------------
def build_spark(app_name: str, extra_conf: dict = None):
    from pyspark.sql import SparkSession

    builder = (
        SparkSession.builder.appName(app_name)
        .master("local[2]")
        .config("spark.jars.packages", KAFKA_PKG)
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.streaming.metricsEnabled", "false")
        # 여러 Spark 드라이버를 연속 기동할 때의 포트 충돌/"Too large frame" 방지:
        # 루프백에 바인딩하고 포트 바인딩 재시도 횟수를 넉넉히 확보.
        .config("spark.driver.bindAddress", "127.0.0.1")
        .config("spark.driver.host", "127.0.0.1")
        .config("spark.port.maxRetries", "64")
    )
    for k, v in (extra_conf or {}).items():
        builder = builder.config(k, v)
    spark = builder.getOrCreate()
    spark.sparkContext.setLogLevel("WARN")
    return spark


def fresh_dir(path: str) -> str:
    """체크포인트/출력 디렉터리를 깨끗하게 초기화."""
    shutil.rmtree(path, ignore_errors=True)
    os.makedirs(path, exist_ok=True)
    return path


def clean_dir(path: str):
    shutil.rmtree(path, ignore_errors=True)


def add_week_root_to_path():
    """레벨 하위 스크립트에서 이 모듈을 import 할 수 있도록 경로를 등록."""
    import sys

    root = os.path.dirname(os.path.abspath(__file__))
    if root not in sys.path:
        sys.path.insert(0, root)

#!/usr/bin/env python3
"""
Capstone Master Pipeline: Full 6-Month Data Engineering Stack (실제 프로덕션 스택)

원클릭 캡스톤 마스터 파이프라인. docker-compose 로 기동된 실제 인프라를 상대로
다음을 진짜로 수행합니다.

  1. 🟢 Ingestion : confluent_kafka.Producer 로 원천 이벤트를 Kafka 토픽에 실제 발행
  2. 🔵 Processing: 실제 Apache Spark(local[*]) 배치 잡이 Kafka 에서 읽어
                   Bronze ➔ Silver ➔ Gold 메달리온 파이프라인 처리
  3. 🟣 Serving   : Gold RFM 마트를 실제 PostgreSQL DW(capstone_dw)에 psycopg2 로 적재

인프라(모두 docker-compose.yml 에 정의됨):
  - Kafka (KRaft)      : localhost:9092
  - Spark              : 드라이버가 local[*] 로 직접 구동 (별도 클러스터 불필요)
  - PostgreSQL DW      : localhost:5432 / db=capstone_dw / de_user:de_password

환경변수로 접속 정보를 오버라이드할 수 있습니다.
  KAFKA_BOOTSTRAP, KAFKA_TOPIC, PG_HOST, PG_PORT, PG_DB, PG_USER, PG_PASSWORD
"""
import json
import os
import time
from datetime import datetime, timedelta

import psycopg2
from confluent_kafka import Producer

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType, StructField, StringType, LongType,
)


# ---------------------------------------------------------------------------
# 설정 (docker-compose.yml 서비스와 일치)
# ---------------------------------------------------------------------------
KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "localhost:9092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "capstone.raw.events")
SPARK_KAFKA_PACKAGE = "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1"

PG_CONF = {
    # 127.0.0.1 로 IPv4 를 강제해 docker 가 게시한 포트(0.0.0.0:5432)에 확실히 연결합니다.
    # (macOS 에서 'localhost' 가 IPv6 ::1 로 먼저 해석되어 다른 로컬 Postgres 로 붙는 문제 방지)
    "host": os.getenv("PG_HOST", "127.0.0.1"),
    "port": int(os.getenv("PG_PORT", "5432")),
    "dbname": os.getenv("PG_DB", "capstone_dw"),
    "user": os.getenv("PG_USER", "de_user"),
    "password": os.getenv("PG_PASSWORD", "de_password"),
}

ANALYSIS_DATE = os.getenv("ANALYSIS_DATE", "2026-09-04")

EVENT_JSON_SCHEMA = StructType([
    StructField("event_id", StringType(), True),
    StructField("user_id", StringType(), True),
    StructField("event_type", StringType(), True),
    StructField("amount", LongType(), True),
    StructField("event_time", StringType(), True),
])


class CapstoneProductionMasterPipeline:
    """Kafka ➔ Spark ➔ PostgreSQL 실제 프로덕션 E2E 파이프라인."""

    def __init__(self):
        self.spark = None

    # -- Spark ---------------------------------------------------------------
    def _build_spark(self) -> SparkSession:
        spark = (
            SparkSession.builder
            .master("local[*]")
            .appName("capstone-master-pipeline")
            # Kafka 커넥터를 Maven 에서 자동 해석 (최초 1회만 다운로드, 이후 캐시)
            .config("spark.jars.packages", SPARK_KAFKA_PACKAGE)
            .config("spark.sql.shuffle.partitions", "8")
            .config("spark.ui.showConsoleProgress", "false")
            .getOrCreate()
        )
        spark.sparkContext.setLogLevel("WARN")
        return spark

    # -- 1. Ingestion : Kafka Producer --------------------------------------
    def produce_events_to_kafka(self, events: list) -> int:
        """confluent_kafka.Producer 로 원천 이벤트를 Kafka 토픽에 실제 발행."""
        print(f"🟢 [1. Ingestion] Kafka({KAFKA_BOOTSTRAP}) 토픽 '{KAFKA_TOPIC}' 로 "
              f"{len(events)}건 원천 이벤트 발행...")
        producer = Producer({
            "bootstrap.servers": KAFKA_BOOTSTRAP,
            "client.id": "capstone-master-producer",
            # 무유실 보장: 모든 ISR 확인 (min.insync.replicas 는 브로커 설정)
            "acks": "all",
            "enable.idempotence": True,
        })

        delivered = {"count": 0}

        def _on_delivery(err, msg):
            if err is None:
                delivered["count"] += 1

        for ev in events:
            producer.produce(
                KAFKA_TOPIC,
                key=str(ev["user_id"]).encode("utf-8"),
                value=json.dumps(ev).encode("utf-8"),
                callback=_on_delivery,
            )
        producer.flush(30)
        print(f"   ✅ Kafka 발행 완료: {delivered['count']}건 (broker ACK 확인)")
        return delivered["count"]

    # -- 2. Processing : Spark 배치 (Kafka ➔ Bronze ➔ Silver ➔ Gold) --------
    def read_bronze_from_kafka(self):
        """🥉 [Bronze] 실제 Spark 배치 잡으로 Kafka 토픽 전체를 읽어 원천 적재."""
        print(f"🔵 [2. Processing] Spark(local[*]) 배치 잡이 Kafka '{KAFKA_TOPIC}' 에서 읽는 중...")
        raw = (
            self.spark.read
            .format("kafka")
            .option("kafka.bootstrap.servers", KAFKA_BOOTSTRAP)
            .option("subscribe", KAFKA_TOPIC)
            .option("startingOffsets", "earliest")
            .option("endingOffsets", "latest")
            .load()
        )
        # Kafka value(binary) ➔ string ➔ JSON 파싱하여 Bronze DataFrame 구성
        bronze = (
            raw.selectExpr("CAST(value AS STRING) AS raw_json", "timestamp AS kafka_ts")
            .withColumn("data", F.from_json("raw_json", EVENT_JSON_SCHEMA))
            .select("data.*", "kafka_ts")
        )
        cnt = bronze.count()
        print(f"   🥉 Bronze 수집 완료: Kafka 에서 {cnt}건 읽음")
        return bronze

    def curate_silver(self, bronze_df):
        """🥈 [Silver] 타입 캐스팅 + 불량 격리 + event_id 중복 제거."""
        silver = (
            bronze_df
            .withColumn("event_type", F.upper(F.col("event_type")))
            .withColumn("event_date", F.to_date(F.col("event_time").substr(1, 10)))
            .filter(
                (F.col("user_id").isNotNull())
                & (F.col("amount").isNotNull())
                & (F.col("amount") > 0)
                & (F.col("event_date").isNotNull())
            )
            .dropDuplicates(["event_id"])
            .selectExpr("event_id", "user_id", "event_type",
                        "amount AS amount_krw", "event_date")
        )
        cnt = silver.count()
        print(f"   🥈 Silver 정제 완료: {cnt}건 (불량/중복 격리 후)")
        return silver

    def aggregate_gold(self, silver_df):
        """🥇 [Gold] 고객별 RFM 세그먼트 마트 집계."""
        payments = silver_df.filter(F.col("event_type") == "PAYMENT")
        gold = (
            payments.groupBy("user_id")
            .agg(
                F.count("*").alias("frequency"),
                F.sum("amount_krw").alias("monetary"),
                F.max("event_date").alias("last_purchase_date"),
            )
            .withColumn(
                "recency_days",
                F.datediff(F.lit(ANALYSIS_DATE).cast("date"), F.col("last_purchase_date")),
            )
            .withColumn(
                "customer_tier",
                F.when(F.col("monetary") >= 100000, "VIP")
                 .when(F.col("frequency") >= 2, "LOYAL")
                 .otherwise("STANDARD"),
            )
            .select("user_id", "recency_days", "frequency", "monetary",
                    "last_purchase_date", "customer_tier")
        )
        cnt = gold.count()
        print(f"   🥇 Gold RFM 마트 집계 완료: {cnt}개 고객 세그먼트")
        return gold

    # -- 3. Serving : PostgreSQL DW -----------------------------------------
    def write_gold_to_postgres(self, gold_df) -> int:
        """🟣 [3. Serving] Gold 마트를 실제 PostgreSQL DW 에 psycopg2 로 멱등 적재."""
        print(f"🟣 [3. Serving] Gold 마트를 PostgreSQL DW({PG_CONF['host']}:{PG_CONF['port']}/"
              f"{PG_CONF['dbname']}) 에 적재...")
        # 집계 결과(소규모)를 드라이버로 수집하여 upsert
        rows = [r.asDict() for r in gold_df.collect()]

        conn = psycopg2.connect(**PG_CONF)
        try:
            with conn, conn.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS gold_rfm_customer_mart (
                        user_id            TEXT PRIMARY KEY,
                        recency_days       INTEGER,
                        frequency          INTEGER NOT NULL,
                        monetary           BIGINT  NOT NULL,
                        last_purchase_date DATE,
                        customer_tier      TEXT    NOT NULL,
                        last_updated       TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                """)
                for r in rows:
                    cur.execute("""
                        INSERT INTO gold_rfm_customer_mart
                            (user_id, recency_days, frequency, monetary,
                             last_purchase_date, customer_tier, last_updated)
                        VALUES (%s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                        ON CONFLICT (user_id) DO UPDATE SET
                            recency_days       = EXCLUDED.recency_days,
                            frequency          = EXCLUDED.frequency,
                            monetary           = EXCLUDED.monetary,
                            last_purchase_date = EXCLUDED.last_purchase_date,
                            customer_tier      = EXCLUDED.customer_tier,
                            last_updated       = CURRENT_TIMESTAMP;
                    """, (
                        r["user_id"], r["recency_days"], r["frequency"], r["monetary"],
                        r["last_purchase_date"], r["customer_tier"],
                    ))
                cur.execute("SELECT COUNT(*) FROM gold_rfm_customer_mart;")
                total = cur.fetchone()[0]
        finally:
            conn.close()
        print(f"   ✅ PostgreSQL 적재 완료: {len(rows)}건 upsert (테이블 총 {total}행)")
        return len(rows)

    # -- Orchestration -------------------------------------------------------
    def execute_e2e_flow(self, events: list) -> dict:
        t0 = time.perf_counter()
        print("🌟 [Capstone E2E Master] Kafka ➔ Spark ➔ PostgreSQL 프로덕션 파이프라인 가동")

        produced = self.produce_events_to_kafka(events)

        self.spark = self._build_spark()
        bronze = self.read_bronze_from_kafka()
        silver = self.curate_silver(bronze).cache()
        gold = self.aggregate_gold(silver)

        print("\n📊 [Gold RFM Mart 미리보기]")
        gold.show(truncate=False)

        gold_written = self.write_gold_to_postgres(gold)

        elapsed_ms = (time.perf_counter() - t0) * 1000
        result = {
            "status": "SUCCESS",
            "kafka_produced": produced,
            "gold_mart_rows": gold_written,
            "latency_ms": round(elapsed_ms, 2),
        }
        print(f"\n✅ [SUCCESS] 캡스톤 E2E 파이프라인 성공 "
              f"(Gold {gold_written}개 세그먼트, 소요: {elapsed_ms:.0f}ms)")
        return result

    def close(self):
        if self.spark is not None:
            self.spark.stop()


def generate_sample_events(n: int = 12) -> list:
    """원클릭 데모용 샘플 이벤트 생성 (일부 불량/중복 포함)."""
    users = ["VIP_101", "USR_202", "USR_303", "VIP_404"]
    events = []
    base = datetime.strptime("2026-08-30T10:00:00", "%Y-%m-%dT%H:%M:%S")
    for i in range(n):
        u = users[i % len(users)]
        events.append({
            "event_id": f"CP-{i:03d}",
            "user_id": u,
            "event_type": "PAYMENT",
            "amount": (i % 6 + 1) * 20000,
            "event_time": (base + timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M:%S"),
        })
    # 불량/중복 케이스 (품질 게이트 검증용)
    events.append({"event_id": "CP-BAD", "user_id": None, "event_type": "PAYMENT",
                   "amount": 5000, "event_time": "2026-08-30T10:00:00"})
    events.append(events[0])  # 중복 event_id
    return events


def main():
    print("=" * 75)
    print("🏆 [Week 24 Capstone] Kafka ➔ Spark ➔ PostgreSQL 프로덕션 E2E Master Pipeline")
    print("=" * 75)
    pipeline = CapstoneProductionMasterPipeline()
    try:
        events = generate_sample_events(12)
        res = pipeline.execute_e2e_flow(events)
        print(f"\n📦 파이프라인 실행 결과: {res}")
    finally:
        pipeline.close()


if __name__ == "__main__":
    main()

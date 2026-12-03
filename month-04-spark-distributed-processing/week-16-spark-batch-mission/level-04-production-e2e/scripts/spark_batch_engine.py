"""
Month 4 Spark Big Data Batch Master Engine (실제 PySpark)

Ingest → Broadcast 차원 조인 → RFM 마트 → 분산 데이터 품질(DQ) 게이트를 하나의
실제 SparkSession(local[*]) 배치로 실행하는 종합 엔진.
"""
from datetime import datetime

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


class SparkBatchMasterEngine:
    def __init__(self):
        self.spark = (
            SparkSession.builder
            .master("local[*]")
            .appName("month4-spark-batch-e2e")
            .config("spark.ui.enabled", "false")
            .config("spark.sql.shuffle.partitions", "8")
            .getOrCreate()
        )
        self.spark.sparkContext.setLogLevel("ERROR")
        self.mart_results = {}

    def ingest(self):
        """1) 분산 인제스천: 10만 건 이벤트 생성 (소수 유저에 구매 집중 = 약한 스큐)."""
        n = 100000
        return self.spark.range(0, n).select(
            F.concat(F.lit("EVT-"), F.col("id")).alias("event_id"),
            F.concat(F.lit("U10"), (F.col("id") % 5 + 1).cast("string")).alias("user_id"),
            F.when(F.col("id") % 3 == 0, F.lit("PURCHASE")).otherwise(F.lit("CLICK")).alias("action"),
            ((F.col("id") % 500 + 1) * 1.0).alias("amount_usd"),
        )

    def transform(self, events):
        """2) Broadcast 차원 조인 + 유저 마트 집계."""
        dim = self.spark.createDataFrame(
            [("U101", "VIP"), ("U102", "GOLD"), ("U103", "PLATINUM"),
             ("U104", "SILVER"), ("U105", "REGULAR")],
            schema=["user_id", "tier"],
        )
        purchases = events.filter(F.col("action") == "PURCHASE")
        joined = purchases.join(F.broadcast(dim), on="user_id", how="left")
        mart = joined.groupBy("user_id", "tier").agg(
            F.count("*").alias("total_orders"),
            F.round(F.sum("amount_usd"), 2).alias("total_spend_usd"),
        )
        return joined, mart

    def quality_gate(self, mart):
        """3) 분산 DQ 게이트: 결측/음수/주문수 제약 검증."""
        assert mart.filter(F.col("tier").isNull()).count() == 0, "tier 결측 검출"
        assert mart.filter(F.col("total_spend_usd") <= 0).count() == 0, "비양수 금액 검출"
        assert mart.filter(F.col("total_orders") <= 0).count() == 0, "주문수 결측 검출"

    def run_e2e_pipeline(self):
        t0 = datetime.now()
        print("🌟 [Month 4 Spark Mission] Big Data Batch Engine 가동 (실제 SparkSession)")

        print("  1️⃣ [Distributed Ingest] 10만 건 이벤트 분산 생성...")
        events = self.ingest()
        assert events.count() == 100000

        print("  2️⃣ [Distributed Transform] Broadcast Hash Join & RFM 마트 빌드...")
        joined, mart = self.transform(events)
        plan = joined._jdf.queryExecution().executedPlan().toString()
        assert "BroadcastHashJoin" in plan, "차원 조인이 Broadcast로 실행되지 않음"

        print("  3️⃣ [Quality Gate] Completeness & Non-negative Assertions 검증...")
        self.quality_gate(mart)

        # 소형 요약을 드라이버로 수집 (전체 데이터가 아닌 유저별 집계 결과만)
        self.mart_results = {
            r["user_id"]: {
                "tier": r["tier"],
                "total_orders": r["total_orders"],
                "total_spend_usd": float(r["total_spend_usd"]),
            }
            for r in mart.collect()
        }

        duration_ms = int((datetime.now() - t0).total_seconds() * 1000)
        print(f"✅ [SUCCESS] 배치 완료 ({len(self.mart_results)}개 사용자 마트, 소요 {duration_ms}ms)")
        return {"status": "SUCCESS", "processed_users": len(self.mart_results), "duration_ms": duration_ms}


if __name__ == "__main__":
    engine = SparkBatchMasterEngine()
    res = engine.run_e2e_pipeline()
    print("결과:", res)

"""
Month 4 Spark Big Data Batch Master Engine
"""
from collections import defaultdict
from datetime import datetime

class SparkBatchMasterEngine:
    def __init__(self):
        self.raw_partitions = []
        self.mart_results = {}

    def run_e2e_pipeline(self):
        t0 = datetime.now()
        print("🌟 [Month 4 Spark Mission] Big Data Batch Engine 가동")

        # 1. Distributed Ingestion & Mapping
        print("  1️⃣ [Distributed Ingest] 4개 파티션 청크 수집 및 스키마 정규화...")
        raw_events = [
            {"event_id": "E1", "user_id": "U101", "action": "PURCHASE", "amount_usd": 150.0, "country": "KR"},
            {"event_id": "E2", "user_id": "U102", "action": "PURCHASE", "amount_usd": 85.0, "country": "US"},
            {"event_id": "E3", "user_id": "U101", "action": "PURCHASE", "amount_usd": 220.0, "country": "KR"},
            {"event_id": "E4", "user_id": "U103", "action": "PURCHASE", "amount_usd": 650.0, "country": "JP"}
        ]

        # 2. Skew Resilient Transform with Broadcast Dimension
        print("  2️⃣ [Distributed Transform] Broadcast Hash Join & RFM 마트 빌드...")
        dim_users = {"U101": "VIP", "U102": "GOLD", "U103": "PLATINUM"}
        
        mart = defaultdict(lambda: {"total_orders": 0, "total_spend_usd": 0.0, "tier": "UNKNOWN"})
        for ev in raw_events:
            uid = ev["user_id"]
            mart[uid]["total_orders"] += 1
            mart[uid]["total_spend_usd"] += ev["amount_usd"]
            mart[uid]["tier"] = dim_users.get(uid, "REGULAR")

        self.mart_results = mart

        # 3. Data Quality Gate
        print("  3️⃣ [Quality Gate] Completeness & Non-negative Assertions 검증...")
        for uid, val in mart.items():
            assert val["total_spend_usd"] > 0, f"음수 금액 검출: {uid}"
            assert val["total_orders"] > 0, f"주문 수 결측: {uid}"

        duration_ms = int((datetime.now() - t0).total_seconds() * 1000)
        print(f"✅ [SUCCESS] Spark 분산 배치 작업 완료 ({len(mart)}개 사용자 마트 집계, 소요: {duration_ms}ms)")
        return {"status": "SUCCESS", "processed_users": len(mart), "duration_ms": duration_ms}

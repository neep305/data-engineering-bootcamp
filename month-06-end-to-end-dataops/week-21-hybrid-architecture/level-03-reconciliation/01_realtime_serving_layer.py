#!/usr/bin/env python3
"""
Week 21 - Level 3 - 실습 01: 실시간 서빙 레이어 (Serving Layer) 캐싱 구조
"""
class MockServingLayerCache:
    def __init__(self):
        self.kv_store = {}

    def set_realtime_metric(self, key: str, value: any, ttl_sec: int = 3600):
        self.kv_store[key] = {"value": value, "ttl": ttl_sec}
        print(f"⚡ [Serving Cache Set] key='{key}' ➔ value={value} (TTL={ttl_sec}s)")

    def get_realtime_metric(self, key: str) -> any:
        return self.kv_store.get(key, {}).get("value")

def main():
    print("=" * 75)
    print("🚀 [Serving Layer Cache] Redis 기반 초저지연 대시보드 서빙 레이어")
    print("=" * 75)
    cache = MockServingLayerCache()
    cache.set_realtime_metric("metric:daily_active_users", 154200)
    print(f"📖 [Cache Lookup] 실시간 DAU: {cache.get_realtime_metric('metric:daily_active_users'):,}")
    print("\n🎉 Level 3 - 01 실습 완료!")

if __name__ == "__main__":
    main()

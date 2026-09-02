#!/usr/bin/env python3
"""
Week 19 - Level 1 - 실습 01: Spark Structured Streaming 소스 정의 및 마이크로 배치 흐름
"""
class MockStreamingQuery:
    def __init__(self, query_name: str):
        self.name = query_name
        self.batch_id = 0

    def process_micro_batch(self, batch_data: list):
        self.batch_id += 1
        print(f"⚡ [Micro-Batch #{self.batch_id}] {len(batch_data)}건 실시간 데이터 유입 및 처리 중...")
        for row in batch_data:
            print(f"  • [Record]: {row}")

def main():
    print("=" * 75)
    print("🚀 [Structured Streaming Basics] spark.readStream 및 마이크로 배치 시뮬레이터")
    print("=" * 75)

    stream_query = MockStreamingQuery("clickstream_aggregator")
    
    # 2번의 마이크로 배치 유입 시뮬레이션
    stream_query.process_micro_batch([{"user_id": "U1", "action": "CLICK", "time": "10:00:01"}])
    stream_query.process_micro_batch([{"user_id": "U2", "action": "PURCHASE", "time": "10:00:03"}])

    print("\n🎉 Level 1 - 01 실습 완료!")

if __name__ == "__main__":
    main()

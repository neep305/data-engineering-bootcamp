#!/usr/bin/env python3
"""
Week 06 - Level 2 - 실습 02: 전통적인 TaskInstance(ti) 기반 명시적 XCom Push & Pull
"""
class MockTaskInstance:
    def __init__(self):
        self._xcom_store = {}

    def xcom_push(self, key: str, value: any):
        self._xcom_store[key] = value
        print(f"📤 [XCom Push] key='{key}' -> value={value}")

    def xcom_pull(self, task_ids: str, key: str) -> any:
        val = self._xcom_store.get(key)
        print(f"📥 [XCom Pull] task_ids='{task_ids}', key='{key}' -> value={val}")
        return val

def producer_task(ti: MockTaskInstance):
    # 전처리 완료된 파일 경로 및 레코드 수 전달
    processed_s3_path = "s3://my-lakehouse-bucket/processed/2026-08-30/sales.parquet"
    row_count = 150000
    
    ti.xcom_push(key="processed_path", value=processed_s3_path)
    ti.xcom_push(key="row_count", value=row_count)

def consumer_task(ti: MockTaskInstance):
    # 선행 태스크의 결과 메타데이터 조회
    target_path = ti.xcom_pull(task_ids="producer_task", key="processed_path")
    rows = ti.xcom_pull(task_ids="producer_task", key="row_count")
    
    print(f"🚀 [Consumer] DW Bulk Copy 실행: {target_path} 경로에서 {rows:,}건 적재 시작!")

def main():
    print("=" * 70)
    print("🚀 [Explicit XCom] TaskInstance를 통한 메타데이터 명시적 교환")
    print("=" * 70)
    
    ti = MockTaskInstance()
    producer_task(ti)
    consumer_task(ti)
    
    print("\n🎉 Level 2 - 02 실습 완료!")

if __name__ == "__main__":
    main()

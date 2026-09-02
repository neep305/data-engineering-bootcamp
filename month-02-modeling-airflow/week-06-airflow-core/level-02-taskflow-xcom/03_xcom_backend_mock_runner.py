#!/usr/bin/env python3
"""
Week 06 - Level 2 - 실습 03: Custom XCom Backend 시뮬레이터 (대용량 데이터 XCom 처리 전략)
"""
import os
import json
import uuid

class CustomS3XComBackend:
    """기본 DB(PostgreSQL/MySQL) 부하를 방지하기 위해 데이터를 S3/로컬 디스크에 저장하고 참조 URI만 XCom에 남김"""
    STORAGE_DIR = "/tmp/airflow_custom_xcom_storage"

    @classmethod
    def serialize_value(cls, value: any) -> str:
        os.makedirs(cls.STORAGE_DIR, exist_ok=True)
        # 데이터가 일정 크기 이상이면 외부 저장소에 쓰고 포인터(URI) 반환
        file_id = f"xcom_{uuid.uuid4().hex}.json"
        target_path = os.path.join(cls.STORAGE_DIR, file_id)
        
        with open(target_path, "w", encoding="utf-8") as f:
            json.dump(value, f)
        
        pointer_uri = f"s3://my-airflow-xcom-bucket/{file_id}"
        print(f"📦 [Custom Backend] 원본 데이터({len(str(value))} bytes) -> S3 저장 완료: {pointer_uri}")
        return pointer_uri

    @classmethod
    def deserialize_value(cls, pointer_uri: str) -> any:
        file_id = pointer_uri.split("/")[-1]
        local_path = os.path.join(cls.STORAGE_DIR, file_id)
        
        with open(local_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        print(f"📖 [Custom Backend] S3에서 원본 데이터 복원 완료 ({len(data)}건)")
        return data

def main():
    print("=" * 70)
    print("🚀 [Custom XCom Backend] 대용량 XCom 전달 안티패턴 극복 실습")
    print("=" * 70)

    # 1만 건의 무거운 데이터 페이로드
    large_dataset = [{"id": i, "data": f"record_payload_{i}" * 10} for i in range(10000)]
    print(f"⚠️ 경고: {len(large_dataset):,}건의 대용량 데이터를 기본 Airflow 메타 DB에 직접 XCom으로 넘기면 DB 병목이 발생합니다.")

    # Custom Backend 적용
    uri_ref = CustomS3XComBackend.serialize_value(large_dataset)
    restored_data = CustomS3XComBackend.deserialize_value(uri_ref)

    print(f"✅ 복원 검증: 첫 번째 레코드 = {restored_data[0]}")
    print("\n🎉 Level 2 - 03 실습 완료!")

if __name__ == "__main__":
    main()

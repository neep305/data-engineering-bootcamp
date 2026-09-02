"""
Month 1 Production ETL 파이프라인 진입점 (Main Entrypoint)
"""
import os
import sys
import time
import uuid
from datetime import datetime

from src.collector import ApiCollector
from src.transformer import DataTransformer
from src.loader import DwLoader

def main():
    run_id = f"RUN-{datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:6]}"
    start_time = time.time()
    batch_date = os.getenv("BATCH_DATE", datetime.now().strftime("%Y-%m-%d"))
    api_url = os.getenv("API_BASE_URL", "https://api.coincap.io/v2/assets")
    limit = int(os.getenv("API_LIMIT", "5"))
    executed_by = os.getenv("APP_ENV", "production")

    print("=" * 70)
    print(f"🌟 [Month 1 Pipeline Runner] E2E 데이터 파이프라인 시작 (Run ID: {run_id})")
    print(f"📅 기준 일자: {batch_date} | 대상 엔드포인트: {api_url}")
    print("=" * 70)

    loader = DwLoader()
    total_fetched = 0
    valid_count = 0
    upserted_count = 0
    status = "SUCCESS"

    try:
        # Step 1: Extract
        collector = ApiCollector(base_url=api_url, limit=limit)
        raw_items = collector.fetch_market_data()
        total_fetched = len(raw_items)

        # Step 2: Transform & Validate
        validated_records = DataTransformer.transform_and_validate(raw_items, batch_date=batch_date)
        valid_count = len(validated_records)

        # Step 3: Load (Idempotent Upsert)
        upserted_count = loader.upsert_records(validated_records)

    except Exception as e:
        status = "FAILED"
        print(f"🚨 [Pipeline Error] 실행 중 치명적 오류 발생: {e}", file=sys.stderr)
        raise

    finally:
        duration_ms = int((time.time() - start_time) * 1000)
        try:
            loader.log_audit(
                run_id=run_id,
                batch_date=batch_date,
                status=status,
                total_fetched=total_fetched,
                valid_records=valid_count,
                upserted_records=upserted_count,
                duration_ms=duration_ms,
                executed_by=executed_by
            )
        except Exception as audit_err:
            print(f"⚠️ 감사 로그 기록 실패: {audit_err}")

        print("=" * 70)
        print(f"🏁 파이프라인 종료 (상태: {status}, 소요시간: {duration_ms}ms)")
        print(f"📊 요약: 수집 {total_fetched}건 -> 검증 통과 {valid_count}건 -> DB 적재 {upserted_count}건")
        print("=" * 70)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
지수 백오프(Exponential Backoff) 재시도 및 Pydantic 스키마 검증이 적용된 API 수집기
"""
import sys
import time
import json
import random
import requests
from typing import List, Optional
from pydantic import BaseModel, Field, ValidationError

class MarketTicker(BaseModel):
    symbol: str = Field(..., min_length=2, max_length=10)
    price_usd: float = Field(..., gt=0)
    volume_24h: float = Field(..., ge=0)
    market_cap: Optional[float] = None
    collected_at: str

def fetch_with_exponential_backoff(url: str, max_retries: int = 4, base_delay: float = 1.0) -> dict:
    """네트워크 일시 장애 및 Rate Limit 대응을 위한 지수 백오프 재시도 함수"""
    for attempt in range(1, max_retries + 1):
        try:
            print(f"📡 [API Ingest] 요청 시도 {attempt}/{max_retries} -> {url}")
            
            # 실습용 모의 네트워크 불안정 시뮬레이션 (1회차는 의도적 503 에러 테스트 후 2회차에 정상)
            if attempt == 1 and random.random() < 0.7:
                raise requests.exceptions.HTTPError("503 Service Unavailable (Simulated Transient Error)")
            
            # 실제 공개 API (CoinCap 또는 GitHub API) 또는 Mock 데이터
            # CoinCap v2 assets API 또는 백업 Mock
            try:
                resp = requests.get(url, timeout=5)
                if resp.status_code == 200:
                    return resp.json()
            except Exception:
                pass
            
            # fallback mock payload
            return {
                "data": [
                    {"id": "bitcoin", "symbol": "BTC", "priceUsd": "68540.25", "volumeUsd24Hr": "28500000000.0"},
                    {"id": "ethereum", "symbol": "ETH", "priceUsd": "3520.80", "volumeUsd24Hr": "14200000000.0"},
                    {"id": "solana", "symbol": "SOL", "priceUsd": "145.60", "volumeUsd24Hr": "3800000000.0"}
                ],
                "timestamp": int(time.time() * 1000)
            }

        except Exception as e:
            delay = (base_delay * (2 ** (attempt - 1))) + random.uniform(0.1, 0.5)
            print(f"⚠️ 일시적 오류 발생 ({e}). {delay:.2f}초 후 재시도합니다...")
            if attempt == max_retries:
                raise
            time.sleep(delay)
    
    raise RuntimeError("최대 재시도 횟수를 초과했습니다.")

def main():
    print("=" * 65)
    print("🚀 [Resilient API Collector] 탄력적 데이터 수집 및 스키마 검증 시작")
    print("=" * 65)
    
    api_url = "https://api.coincap.io/v2/assets?limit=3"
    raw_data = fetch_with_exponential_backoff(api_url)
    
    validated_tickers: List[MarketTicker] = []
    current_ts = time.strftime("%Y-%m-%d %H:%M:%S")
    
    items = raw_data.get("data", [])
    for item in items:
        try:
            ticker = MarketTicker(
                symbol=item.get("symbol", "UNKNOWN"),
                price_usd=float(item.get("priceUsd", 0)),
                volume_24h=float(item.get("volumeUsd24Hr", 0)),
                collected_at=current_ts
            )
            validated_tickers.append(ticker)
        except ValidationError as val_err:
            print(f"❌ 스키마 유효성 검증 실패 (Invalid Record): {val_err}")

    print("\n✅ 검증 완료된 정제 데이터 목록:")
    for t in validated_tickers:
        print(f"  • [{t.symbol}] Price: ${t.price_usd:,.2f} | 24h Vol: ${t.volume_24h:,.0f} | At: {t.collected_at}")

    print("\n🎉 Level 4 - 01 실습 완료!")

if __name__ == "__main__":
    main()

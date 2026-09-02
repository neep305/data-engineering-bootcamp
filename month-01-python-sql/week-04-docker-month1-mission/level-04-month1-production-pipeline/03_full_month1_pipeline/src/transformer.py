"""
데이터 정제, 형변환 및 Pydantic 스키마 유효성 검증 모듈
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field, ValidationError

class AssetPriceRecord(BaseModel):
    asset_id: str = Field(..., min_length=1)
    symbol: str = Field(..., min_length=1, max_length=20)
    asset_name: str = Field(..., min_length=1, max_length=100)
    price_usd: float = Field(..., gt=0)
    market_cap_usd: Optional[float] = Field(None, ge=0)
    volume_24h_usd: Optional[float] = Field(None, ge=0)
    change_pct_24h: Optional[float] = None
    batch_date: str

class DataTransformer:
    @staticmethod
    def transform_and_validate(raw_items: List[Dict[str, Any]], batch_date: str) -> List[AssetPriceRecord]:
        print(f"🧹 [Transformer] 데이터 정제 및 스키마 검증 시작 (입력 건수: {len(raw_items)})")
        valid_records: List[AssetPriceRecord] = []
        seen_symbols = set()

        for item in raw_items:
            try:
                symbol = item.get("symbol", "").upper().strip()
                if not symbol or symbol in seen_symbols:
                    continue  # 중복 심볼 제거

                record = AssetPriceRecord(
                    asset_id=item.get("id", "unknown").strip(),
                    symbol=symbol,
                    asset_name=item.get("name", symbol).strip(),
                    price_usd=float(item.get("priceUsd", 0)),
                    market_cap_usd=float(item.get("marketCapUsd", 0)) if item.get("marketCapUsd") else None,
                    volume_24h_usd=float(item.get("volumeUsd24Hr", 0)) if item.get("volumeUsd24Hr") else None,
                    change_pct_24h=float(item.get("changePercent24Hr", 0)) if item.get("changePercent24Hr") else None,
                    batch_date=batch_date
                )
                valid_records.append(record)
                seen_symbols.add(symbol)

            except (ValidationError, ValueError, TypeError) as ex:
                print(f"⚠️ [Transformer] 무효 데이터 필터링 제외: {item.get('symbol')} (사유: {ex})")

        print(f"✅ [Transformer] 정제 완료! (유효 레코드: {len(valid_records)}/{len(raw_items)})")
        return valid_records

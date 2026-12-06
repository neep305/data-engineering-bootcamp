#!/usr/bin/env python3
"""
Week 26 - 공용 모듈: 주문(orders) 배치의 데이터 계약(Data Contract)

Level 1에서 단계별로 만든 스키마를 하나로 모은 '정식 계약'입니다.
Level 3(격리/알림)과 Level 4(E2E)는 이 계약을 그대로 가져다 씁니다.

계약 내용 (생산자 ↔ 소비자 약속)
  - 컬럼 집합이 정확히 일치해야 한다 (strict) → 컬럼 추가/삭제/이름 변경은 '배치 단위' 실패
  - order_id   : 'ORD-' + 5자리 숫자, 배치 안에서 유일
  - customer_id: 필수
  - order_ts   : 타임스탬프로 변환 가능해야 함
  - amount     : 0보다 큼
  - currency   : KRW / USD / JPY
  - status     : placed / shipped / cancelled / refunded
  - country    : 통화와 국가 조합이 일치 (KRW↔KR, USD↔US, JPY↔JP)
"""
import pandas as pd
import pandera.pandas as pa
from pandera.typing import Series

ORDER_COLUMNS = ["order_id", "customer_id", "order_ts", "amount", "currency", "status", "country"]
VALID_CURRENCIES = ["KRW", "USD", "JPY"]
VALID_STATUSES = ["placed", "shipped", "cancelled", "refunded"]
CURRENCY_COUNTRY = {"KRW": "KR", "USD": "US", "JPY": "JP"}


class OrdersContract(pa.DataFrameModel):
    order_id: Series[str] = pa.Field(str_matches=r"^ORD-\d{5}$", unique=True)
    customer_id: Series[str] = pa.Field(nullable=False)
    order_ts: Series[pd.Timestamp] = pa.Field(nullable=False)
    amount: Series[float] = pa.Field(gt=0)
    currency: Series[str] = pa.Field(isin=VALID_CURRENCIES)
    status: Series[str] = pa.Field(isin=VALID_STATUSES)
    country: Series[str] = pa.Field(isin=sorted(set(CURRENCY_COUNTRY.values())))

    @pa.dataframe_check(error="country_matches_currency")
    def country_matches_currency(cls, df: pd.DataFrame) -> Series[bool]:
        """행 단위 교차 컬럼 검사: 통화에 맞는 국가인지 확인합니다."""
        return df["currency"].map(CURRENCY_COUNTRY) == df["country"]

    class Config:
        strict = True   # 계약에 없는 컬럼이 오거나, 있어야 할 컬럼이 없으면 실패
        coerce = True   # CSV 문자열을 선언된 타입으로 변환 (변환 실패도 품질 실패로 기록)


def read_batch(csv_path) -> pd.DataFrame:
    """CSV를 '모두 문자열'로 읽습니다. 타입 변환은 계약(coerce)이 책임집니다."""
    return pd.read_csv(csv_path, dtype=str, keep_default_na=True)

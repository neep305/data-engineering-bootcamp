"""
Week 26 공용 모듈: pandera failure_cases → 규칙별/행별 리포트 변환

Level 1-02에서 처음 소개하고, Level 3·4의 격리(Quarantine) 라우터가 재사용합니다.
"""
import pandas as pd


def summarize_failures(failure_cases: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """failure_cases → (규칙별 집계, 행별 사유) 두 개의 리포트로 변환."""
    fc = failure_cases.copy()
    # 교차 컬럼(dataframe) 체크는 행 하나가 컬럼 수만큼 중복 보고되므로 (행, 규칙) 기준으로 정리
    fc["rule"] = fc.apply(
        lambda r: r["check"] if r["schema_context"] == "DataFrameSchema" else f"{r['column']}:{r['check']}",
        axis=1,
    )
    row_level = fc[fc["index"].notna()].drop_duplicates(subset=["index", "rule"])

    by_rule = (
        row_level.groupby("rule").size().rename("failed_rows").reset_index()
        .sort_values("failed_rows", ascending=False)
    )
    by_row = (
        row_level.groupby("index")["rule"].apply(lambda s: "; ".join(sorted(s))).rename("dq_reasons").reset_index()
    )
    return by_rule, by_row


def has_schema_level_failure(failure_cases: pd.DataFrame) -> bool:
    """index가 없는 실패 = 특정 행이 아닌 '배치 전체'의 문제 (컬럼 누락/추가 등)."""
    return bool(failure_cases["index"].isna().any())

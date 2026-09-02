#!/usr/bin/env python3
"""
Week 14 - Level 4 - 실습 02: Apache Arrow 기반 Pandas Vectorized UDF (Scalar UDF)
"""
def explain_vectorized_pandas_udf():
    print("=" * 75)
    print("🚀 [Vectorized Pandas UDF] Apache Arrow를 활용한 초고속 C 레벨 연산")
    print("=" * 75)

    code_example = """
    from pyspark.sql.functions import pandas_udf
    import pandas as pd

    @pandas_udf('double')
    def calculate_commission_vectorized(amount: pd.Series, rate: pd.Series) -> pd.Series:
        # C 레벨 벡터화 연산 (행 단위 loop 없음!)
        return amount * rate
    """
    print(code_example)
    print("-" * 75)
    print("✨ 핵심 혁신 (Apache Arrow):")
    print("  • JVM과 Python 프로세스가 메모리 복사 없이 동일한 Apache Arrow Columnar Format을 공유(Zero-Copy)")
    print("  • Python 내부에서 NumPy / C 기반 벡터화 연산으로 수십만 행을 한 번에 일괄 처리")
    print("  • 일반 Python UDF 대비 약 10배~30배 빠른 처리 속도 달성!")

def main():
    explain_vectorized_pandas_udf()
    print("\n🎉 Level 4 - 02 실습 완료!")

if __name__ == "__main__":
    main()

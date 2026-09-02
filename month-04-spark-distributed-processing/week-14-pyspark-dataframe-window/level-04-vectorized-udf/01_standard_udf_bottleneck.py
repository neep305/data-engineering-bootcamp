#!/usr/bin/env python3
"""
Week 14 - Level 4 - 실습 01: Standard Python UDF의 JVM 직렬화 병목 분석
"""
def explain_standard_udf_bottleneck():
    print("=" * 75)
    print("🚀 [Standard UDF Bottleneck] Row-by-Row UDF의 성능 저하 원인")
    print("=" * 75)

    arch_flow = """
    [JVM Executor Engine] 
         │ (Row 단위 직렬화 - Pickle) ➔ 느린 소켓 IPC 통신
         ▼
    [Python Worker Process] (GIL 제약, 한 행씩 UDF 함수 연산)
         │ (결과 직렬화 - Pickle) ➔ 소켓 반환
         ▼
    [JVM Executor Engine] (역직렬화 후 집계)
    """
    print(arch_flow)
    print("-" * 75)
    print("🚨 치명적 단점:")
    print("  1. 매 Row마다 JVM ➔ Python 프로세스 간 IPC 데이터 복사 및 Pickle 직렬화 오버헤드 발생")
    print("  2. Spark의 Catalyst Optimizer 및 WholeStageCodegen 최적화가 완전히 중단(Blackbox)됨")
    print("  3. 대용량(수천만 행) 처리 시 네이티브 함수(Built-in) 대비 최대 10~50배 느려짐")

def main():
    explain_standard_udf_bottleneck()
    print("\n🎉 Level 4 - 01 실습 완료!")

if __name__ == "__main__":
    main()

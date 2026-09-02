#!/usr/bin/env python3
"""
Week 09 - Level 2 - 실습 03: S3 스토리지 비용 절감 시뮬레이터 (10TB 데이터 기준)
"""
def calculate_storage_savings(data_tb: float = 10.0):
    print("=" * 75)
    print(f"📊 [S3 Cost Simulator] {data_tb} TB 데이터 레이크 월별 보관 비용 분석")
    print("=" * 75)

    data_gb = data_tb * 1024
    
    # GB당 월 단가 (AWS ap-northeast-2 서울 리전 기준)
    price_standard = 0.023       # S3 Standard
    price_standard_ia = 0.0125   # S3 Standard-IA
    price_glacier_ir = 0.004     # S3 Glacier Instant Retrieval
    price_deep_archive = 0.00099 # S3 Glacier Deep Archive

    cost_all_standard = data_gb * price_standard
    
    # 계층화 시나리오: 최근 10% Standard, 20% IA, 40% Glacier, 30% Deep Archive
    cost_tiered = (
        (data_gb * 0.10 * price_standard) +
        (data_gb * 0.20 * price_standard_ia) +
        (data_gb * 0.40 * price_glacier_ir) +
        (data_gb * 0.30 * price_deep_archive)
    )

    savings = cost_all_standard - cost_tiered
    savings_pct = (savings / cost_all_standard) * 100

    print(f"💸 [1] Standard 단일 보관 시 월 비용   : ${cost_all_standard:,.2f} USD (약 {cost_all_standard*1350:,.0f}원)")
    print(f"💰 [2] Lifecycle 계층화 적용 시 월 비용 : ${cost_tiered:,.2f} USD (약 {cost_tiered*1350:,.0f}원)")
    print("-" * 75)
    print(f"🎉 월간 절감액: ${savings:,.2f} USD ({savings_pct:.1f}% 비용 절감!)")

def main():
    calculate_storage_savings(10.0)
    print("\n🎉 Level 2 - 03 실습 완료!")

if __name__ == "__main__":
    main()

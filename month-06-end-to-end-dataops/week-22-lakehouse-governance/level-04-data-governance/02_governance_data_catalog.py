#!/usr/bin/env python3
"""
Week 22 - Level 4 - 실습 02: 데이터 거버넌스 및 PII 마스킹 컬럼 레벨 접근 제어
"""
def query_with_governance_masking(role: str, raw_row: dict) -> dict:
    print(f"🔒 [Access Control] 요청자 역할: '{role}'")
    
    masked_row = raw_row.copy()
    if role == "ANALYST":
        # 주민번호/전화번호 마스킹
        masked_row["ssn"] = "***-**-****"
        masked_row["phone"] = "010-****-" + raw_row["phone"][-4:]
        print("  🎭 [PII Masking Applied] 민감 정보 마스킹 완료")
    elif role == "ADMIN":
        print("  👑 [Full Access Granted] 원본 데이터 열람 허용")
    else:
        raise PermissionError(f"허용되지 않은 역할: {role}")
        
    return masked_row

def main():
    print("=" * 75)
    print("🚀 [Data Governance Catalog] 역할 기반 접근 제어(RBAC) 및 PII 마스킹")
    print("=" * 75)

    sample = {"user_id": "U101", "ssn": "900101-1234567", "phone": "010-1234-5678", "amount": 150000}
    
    print("\n--- [시나리오 1: 일반 데이터 분석가] ---")
    res_analyst = query_with_governance_masking("ANALYST", sample)
    print(f"결과: {res_analyst}")

    print("\n--- [시나리오 2: 보안 관리자] ---")
    res_admin = query_with_governance_masking("ADMIN", sample)
    print(f"결과: {res_admin}")

    print("\n🎉 Level 4 - 02 실습 완료!")

if __name__ == "__main__":
    main()

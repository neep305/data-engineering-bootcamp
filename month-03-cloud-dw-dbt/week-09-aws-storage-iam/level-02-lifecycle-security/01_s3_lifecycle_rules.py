#!/usr/bin/env python3
"""
Week 09 - Level 2 - 실습 01: S3 수명 주기(Lifecycle Configuration) 규칙 정의
"""
import json

def get_data_lake_lifecycle_policy():
    policy = {
        "Rules": [
            {
                "ID": "DataLakeTieringAndRetentionPolicy",
                "Status": "Enabled",
                "Filter": {"Prefix": "raw_logs/"},
                "Transitions": [
                    {
                        "Days": 30,
                        "StorageClass": "STANDARD_IA"  # 30일 후 드물게 접근하는 계층으로 이동
                    },
                    {
                        "Days": 90,
                        "StorageClass": "GLACIER_IR"    # 90일 후 즉시 검색 Glacier로 이동
                    },
                    {
                        "Days": 365,
                        "StorageClass": "DEEP_ARCHIVE"  # 1년 후 초저비용 영구 보관 계층으로 이동
                    }
                ],
                "Expiration": {
                    "Days": 1095                        # 3년(1095일) 경과 시 규정 준수 만료 삭제
                },
                "NoncurrentVersionExpiration": {
                    "NoncurrentDays": 14                # 구버전 객체는 14일 후 영구 삭제
                }
            }
        ]
    }

    print("=" * 75)
    print("🚀 [S3 Lifecycle Policy] 스토리지 비용 70% 이상 절감을 위한 계층화 규칙")
    print("=" * 75)
    print(json.dumps(policy, indent=2))
    return policy

def main():
    get_data_lake_lifecycle_policy()
    print("\n🎉 Level 2 - 01 실습 완료!")

if __name__ == "__main__":
    main()

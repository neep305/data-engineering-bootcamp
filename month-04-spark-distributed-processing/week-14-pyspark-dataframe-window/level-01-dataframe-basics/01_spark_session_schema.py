#!/usr/bin/env python3
"""
Week 14 - Level 1 - 실습 01: PySpark DataFrame StructType 명시적 스키마 선언
"""
class MockStructField:
    def __init__(self, name, dataType, nullable=True):
        self.name = name
        self.dataType = dataType
        self.nullable = nullable

class MockStructType:
    def __init__(self, fields: list):
        self.fields = fields

    def __str__(self):
        return "StructType([\n  " + ",\n  ".join(f"StructField('{f.name}', {f.dataType}, {f.nullable})" for f in self.fields) + "\n])"

def main():
    print("=" * 75)
    print("🚀 [PySpark Schema] 스키마 추론(Schema Inference) 방지 및 명시적 선언")
    print("=" * 75)

    # 대용량 프로덕션 환경에서는 스키마 추론 시 전체 파일을 1회 스캔하므로 반드시 StructType 명시
    user_schema = MockStructType([
        MockStructField("user_id", "StringType", False),
        MockStructField("event_timestamp", "TimestampType", False),
        MockStructField("amount", "DecimalType(12, 2)", True),
        MockStructField("country_code", "StringType", True)
    ])

    print("📄 명시적으로 정의된 Spark Schema:")
    print(user_schema)
    print("\n💡 이점: 1) 스토리지 I/O 50% 절감, 2) 예기치 않은 데이터 타입 왜곡 방지, 3) 널 안정성(Nullable) 보장")
    print("🎉 Level 1 - 01 실습 완료!")

if __name__ == "__main__":
    main()

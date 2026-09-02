#!/usr/bin/env python3
"""
Week 07 - Level 3 - 실습 03: Dynamic Task Mapping (.expand())을 활용한 런타임 가변 태스크 병렬화
"""
def discover_partition_files() -> list:
    """런타임에 처리할 S3 파티션 파일 목록을 동적으로 조회 (예: 4개 파티션)"""
    files = [
        "s3://raw-bucket/year=2026/part-01.parquet",
        "s3://raw-bucket/year=2026/part-02.parquet",
        "s3://raw-bucket/year=2026/part-03.parquet",
        "s3://raw-bucket/year=2026/part-04.parquet"
    ]
    print(f"🔍 [Discover Files] 런타임 감지된 파일 목록: {len(files)}개")
    return files

def process_single_file_task(file_uri: str):
    """각 파일마다 1개씩 동적으로 생성되는 매핑 태스크"""
    file_name = file_uri.split("/")[-1]
    print(f"  ⚡ [Mapped Task Instance] 병렬 처리 실행 중 -> {file_name}")

def main():
    print("=" * 75)
    print("🚀 [Dynamic Task Mapping] Airflow 2.3+ .expand() 기반 런타임 병렬화")
    print("=" * 75)

    # 1. 파일 목록 동적 탐색
    file_list = discover_partition_files()

    # 2. .expand()를 통한 런타임 매핑 태스크 실행 시뮬레이션
    print("\n📦 태스크 매핑 실행: process_single_file.expand(file_uri=file_list)")
    for f in file_list:
        process_single_file_task(f)

    print(f"\n✅ 런타임에 가변적으로 {len(file_list)}개의 Task Instance가 동시 생성되어 병렬 처리되었습니다.")
    print("🎉 Level 3 - 03 실습 완료!")

if __name__ == "__main__":
    main()

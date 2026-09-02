#!/usr/bin/env python3
"""
Week 09 - Level 1 - 실습 02: 대용량 데이터 전송을 위한 S3 Multipart Upload 원리
"""
def simulate_multipart_upload(file_size_mb: int = 500, part_size_mb: int = 100):
    print("=" * 75)
    print(f"🚀 [S3 Multipart Upload] {file_size_mb}MB 대용량 파일 분할 병렬 업로드")
    print("=" * 75)

    num_parts = (file_size_mb + part_size_mb - 1) // part_size_mb
    print(f"📦 전체 파일 크기: {file_size_mb} MB ➔ {num_parts}개 파트({part_size_mb}MB 단위)로 분할")
    print("1️⃣ [Initiate] CreateMultipartUpload 호출 ➔ UploadId 발급: 'mp-upload-881923'")

    parts_etags = []
    for part_num in range(1, num_parts + 1):
        etag = f'"etag_hash_part_{part_num}"'
        parts_etags.append({"PartNumber": part_num, "ETag": etag})
        print(f"  ⚡ [Part #{part_num}] UploadPart 완료 ({part_size_mb}MB 전송) ➔ ETag: {etag}")

    print("2️⃣ [Complete] CompleteMultipartUpload 호출 ➔ 전체 파트 무결성 검증 및 객체 결합")
    print("✅ [SUCCESS] 500MB 대용량 데이터 업로드 완료 (네트워크 끊김 시 실패한 파트만 재전송 가능)")

def main():
    simulate_multipart_upload()
    print("\n🎉 Level 1 - 02 실습 완료!")

if __name__ == "__main__":
    main()

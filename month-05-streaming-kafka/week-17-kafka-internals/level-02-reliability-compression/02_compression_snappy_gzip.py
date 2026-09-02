#!/usr/bin/env python3
"""
Week 17 - Level 2 - 실습 02: Kafka 메시지 압축 코덱 (Snappy vs Zstd vs Gzip) 비교
"""
def compare_compression_codecs():
    print("=" * 75)
    print("🚀 [Kafka Compression Codecs] 처리량(Throughput) vs 압축률 비교")
    print("=" * 75)

    codecs = [
        ("snappy", "매우 빠름 (CPU 오버헤드 최소)", "중간 (약 50% 압축)", "실시간 고속 스트리밍, 로그 수집의 기본 표준 (추천)"),
        ("zstd", "빠름 (최신 알고리즘)", "매우 높음 (약 70% 압축)", "Kafka 2.1+ 도입된 차세대 코덱, 고압축 & 고속 균형 최고 (강력 추천)"),
        ("gzip", "느림 (높은 CPU 점유율)", "최고 수준 (약 75% 압축)", "대역폭이 매우 제한적인 네트워크 전송에 제한적 사용"),
        ("none", "압축 없음", "0%", "압축 해제 연산조차 아까운 초저지연(Microsecond) 환경")
    ]

    print(f"{'Codec':<10} | {'CPU 속도':<25} | {'압축률':<20} | {'적합한 워크로드'}")
    print("-" * 80)
    for name, cpu, ratio, fit in codecs:
        print(f"{name:<10} | {cpu:<25} | {ratio:<20} | {fit}")

def main():
    compare_compression_codecs()
    print("\n🎉 Level 2 - 02 실습 완료!")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Week 07 - Level 4 - 실습 01: DockerOperator 기반 패키지 충돌 방지 및 실행 환경 격리
"""
import json

def simulate_docker_operator(image: str, command: str, environment: dict):
    print("=" * 75)
    print(f"🚀 [DockerOperator] 컨테이너 기반 격리 실행 -> Image: '{image}'")
    print("=" * 75)
    print(f"🐳 [Container Spec] Command    : {command}")
    print(f"🔒 [Container Spec] Environment: {json.dumps(environment)}")
    print("⏳ Docker 소켓(/var/run/docker.sock)을 통해 컨테이너 스폰 및 실행 중...")
    
    # 가상 컨테이너 실행 시뮬레이션
    print("  📦 [Docker Log] Python 3.9 + 구버전 pandas 1.2 격리 환경 로드 완료")
    print("  📦 [Docker Log] 레거시 통계 머신러닝 모델 추론 완료")
    print("✅ [SUCCESS] 컨테이너가 성공적으로 종료(Exit 0)되고 호스트 리소스가 자동 정리되었습니다.")
    print("💡 장점: Airflow 워커 환경에 무거운 패키지를 설치할 필요 없이 태스크별로 완전 독립된 Python 버전을 사용 가능합니다.")

def main():
    simulate_docker_operator(
        image="company-ml-model:v1.4.2",
        command="python run_inference.py --input /data/input.parquet",
        environment={"APP_ENV": "production", "BATCH_DATE": "2026-08-30"}
    )
    print("\n🎉 Level 4 - 01 실습 완료!")

if __name__ == "__main__":
    main()

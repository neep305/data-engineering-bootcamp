#!/usr/bin/env python3
"""Week 20 - Level 2: 실시간 이상 감지 & 슬라이딩 윈도우 통합 러너

전제: Kafka 브로커(localhost:9092) 가동 + JAVA_HOME(Java 17) + spark-sql-kafka 커넥터.
각 Spark 잡은 SparkSession 격리를 위해 개별 서브프로세스로 실행한다.
"""
import os
import subprocess
import sys


def run_script(script_dir: str, filename: str):
    print(f"\n########## ▶ {filename} ##########\n")
    subprocess.run([sys.executable, os.path.join(script_dir, filename)], check=True)


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    run_script(script_dir, "01_realtime_fraud_anomaly_stream.py")
    run_script(script_dir, "02_streaming_sliding_window.py")
    print("\n🎉 Week 20 - Level 2 실습 완료!")


if __name__ == "__main__":
    main()

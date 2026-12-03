#!/usr/bin/env python3
"""
Week 17 - Level 1 통합 실행 러너: Topic & Partitions

실제 브로커를 대상으로 01, 02 실습을 순차 실행하고 각 단계 성공을 검증합니다.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def run_step(filename: str, title: str) -> None:
    print("\n" + "#" * 75)
    print(f"# ▶ {title}")
    print("#" * 75)
    result = subprocess.run([sys.executable, os.path.join(HERE, filename)], text=True)
    assert result.returncode == 0, f"{title} 실행 실패 (returncode={result.returncode})"


def main():
    run_step("01_topic_partition_isr_model.py", "Level 1-01: 파티션 분산 & Leader-ISR 모델")
    run_step("02_offset_commit_semantics.py", "Level 1-02: At-Least-Once vs Exactly-Once")
    print("\n🎉 Week 17 - Level 1 완료!")


if __name__ == "__main__":
    main()

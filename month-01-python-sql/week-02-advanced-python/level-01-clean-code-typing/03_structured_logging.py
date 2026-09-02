#!/usr/bin/env python3
"""
Level 1 - 실습 03: 데이터 파이프라인 표준 구조화 로깅 (Structured Logging)
"""
import os
import sys
import json
import logging
from datetime import datetime

class JsonFormatter(logging.Formatter):
    """실무 Logstash / CloudWatch / Datadog 연동을 위한 JSON 포맷터"""
    def format(self, record):
        log_obj = {
            "timestamp": datetime.fromtimestamp(record.created).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "line": record.lineno
        }
        if record.exc_info:
            log_obj["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_obj, ensure_ascii=False)

def setup_pipeline_logger(name: str = "ETL_Pipeline") -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    # 1. 콘솔 핸들러 (사람이 읽기 편한 포맷)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] (%(filename)s:%(lineno)d) -> %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    console_handler.setFormatter(console_formatter)

    # 2. 파일 핸들러 (JSON 형태 구조화 로그)
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)
    file_handler = logging.FileHandler(os.path.join(log_dir, "pipeline_execution.jsonl"), encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(JsonFormatter())

    logger.handlers.clear()
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return logger

def main():
    print("=" * 65)
    print("🚀 [Structured Logging] 데이터 파이프라인 로깅 실습")
    print("=" * 65)

    logger = setup_pipeline_logger("BatchJob")

    logger.info("파이프라인 초기화 완료 (DB 접속 풀 준비 완료)")
    logger.debug("환경 변수 로드 완료: BATCH_SIZE=5000")

    # 정상 처리 로깅
    logger.info("소스 API로부터 15,000건 데이터 수집 완료")

    # 예외 발생 및 트레이스 로깅 시뮬레이션
    try:
        logger.info("데이터 변환 작업 진행 중...")
        result = 100 / 0  # ZeroDivisionError 발생
    except Exception as e:
        logger.error("데이터 변환 중 치명적 에러 발생!", exc_info=True)

    print("\n📄 logs/pipeline_execution.jsonl 파일에 기록된 최신 JSON 로그:")
    with open("logs/pipeline_execution.jsonl", "r", encoding="utf-8") as f:
        lines = f.readlines()
        for line in lines[-2:]:
            print("  " + line.strip())

    print("\n🎉 Level 1 - 03 실습 완료!")

if __name__ == "__main__":
    main()

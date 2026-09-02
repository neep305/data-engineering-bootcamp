# ==============================================================================
# Python 데이터 파싱 단일 단계 Dockerfile
# ==============================================================================
FROM python:3.11-alpine

# 시스템 메타데이터 및 작업 디렉토리 지정
LABEL maintainer="de-bootcamp"
WORKDIR /app

# 파이썬 출력 버퍼링 비활성화 (로그 즉시 출력)
ENV PYTHONUNBUFFERED=1

# 소스 코드 복사
COPY app.py /app/app.py

# 컨테이너 실행 기본 명령어
CMD ["python", "app.py"]

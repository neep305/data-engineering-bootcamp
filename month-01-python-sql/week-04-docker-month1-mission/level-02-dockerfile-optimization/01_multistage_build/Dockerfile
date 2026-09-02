# ==============================================================================
# Multi-Stage Build 최적화 Dockerfile
# ==============================================================================

# [Stage 1: Builder] 무거운 컴파일러와 C 헤더가 필요한 빌드 단계
FROM python:3.11-slim AS builder

WORKDIR /build

# C 확장 모듈 컴파일에 필요한 도구 설치
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# --user 플래그로 /root/.local 에 휠 패키지 빌드 및 설치
RUN pip install --no-cache-dir --user -r requirements.txt


# [Stage 2: Runner] 컴파일 도구를 완전히 배제한 초경량 보안 런타임
FROM python:3.11-slim AS runner

WORKDIR /app

# 런타임에 필요한 동적 라이브러리만 최소 설치
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

# Stage 1(builder)에서 설치된 패키지만 복사
COPY --from=builder /root/.local /root/.local
COPY etl_job.py /app/etl_job.py

# PATH 환경변수 설정 및 버퍼링 해제
ENV PATH=/root/.local/bin:$PATH
ENV PYTHONUNBUFFERED=1

CMD ["python", "etl_job.py"]

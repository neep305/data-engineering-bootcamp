# ==============================================================================
# Week 04 Level 2 과제 정답: Stage 1 설치 경로를 --user(/root/.local) → --prefix=/install 로 변경
# 빌드 컨텍스트: level-02-dockerfile-optimization/01_multistage_build
#   docker build -f exercises/solutions/ex2_multistage/Dockerfile -t de-multistage-etl:prefix \
#       level-02-dockerfile-optimization/01_multistage_build
# ==============================================================================

# [Stage 1: Builder]
FROM python:3.11-slim AS builder
WORKDIR /build
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
# /install 아래에 site-packages 와 실행 파일(bin)을 모아 설치 → 런타임 단계로 통째로 복사하기 쉬움
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# [Stage 2: Runner]
FROM python:3.11-slim AS runner
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*
# /usr/local 은 기본 PATH 와 sys.path 에 포함되므로 PATH/PYTHONPATH 설정이 필요 없음
COPY --from=builder /install /usr/local
COPY etl_job.py /app/etl_job.py
ENV PYTHONUNBUFFERED=1
CMD ["python", "etl_job.py"]

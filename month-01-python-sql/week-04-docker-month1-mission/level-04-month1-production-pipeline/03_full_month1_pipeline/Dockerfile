# ==============================================================================
# Month 1 종합 미션: Multi-Stage Production ETL Dockerfile
# ==============================================================================

# [Stage 1: Builder]
FROM python:3.11-slim AS builder

WORKDIR /build

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt


# [Stage 2: Production Runner]
FROM python:3.11-slim AS runner

WORKDIR /app

# 런타임 최소 의존성 및 보안 비특권 계정 설정
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd -g 10001 de_group \
    && useradd -u 10001 -g de_group -s /bin/sh -m de_user

# Builder 단계의 Python 패키지만 복사
COPY --from=builder /root/.local /home/de_user/.local
COPY src/ /app/src/

RUN chown -R de_user:de_group /app /home/de_user

USER de_user

ENV PATH=/home/de_user/.local/bin:$PATH
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

CMD ["python", "src/main.py"]

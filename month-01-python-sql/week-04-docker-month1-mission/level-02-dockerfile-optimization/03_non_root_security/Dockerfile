# ==============================================================================
# Non-root User 보안 강화 Dockerfile
# ==============================================================================
FROM python:3.11-slim

# 보안: UID 10001의 비특권(Non-root) 전용 시스템 계정 생성
RUN groupadd -g 10001 appgroup && \
    useradd -u 10001 -g appgroup -s /bin/sh -m appuser

WORKDIR /app

COPY app.py /app/app.py

# 파일 소유권을 appuser로 변경
RUN chown -R appuser:appgroup /app

# 컨테이너 실행 사용자를 root에서 appuser로 전환
USER appuser

ENV PYTHONUNBUFFERED=1

CMD ["python", "app.py"]

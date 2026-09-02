# ==============================================================================
# API Collector 컨테이너 Dockerfile
# ==============================================================================
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY api_collector.py .

ENV PYTHONUNBUFFERED=1

CMD ["python", "api_collector.py"]

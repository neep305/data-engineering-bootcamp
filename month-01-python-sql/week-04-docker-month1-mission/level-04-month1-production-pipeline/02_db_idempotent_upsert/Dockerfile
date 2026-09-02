FROM python:3.11-slim

WORKDIR /app

COPY schema.sql upsert_pipeline.py /app/

ENV PYTHONUNBUFFERED=1

CMD ["python", "upsert_pipeline.py"]

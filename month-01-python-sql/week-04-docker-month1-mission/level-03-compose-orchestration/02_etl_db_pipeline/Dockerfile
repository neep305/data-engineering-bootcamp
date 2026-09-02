FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir psycopg2-binary==2.9.9

COPY etl_pipeline.py /app/etl_pipeline.py

ENV PYTHONUNBUFFERED=1

CMD ["python", "etl_pipeline.py"]

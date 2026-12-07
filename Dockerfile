FROM python:3.11-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app/src
ENV HF_HOME=/app/.cache/huggingface

RUN pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu torch

COPY requirements.txt .

RUN grep -v '^torch$' requirements.txt > /tmp/requirements.txt \
    && pip install --no-cache-dir -r /tmp/requirements.txt

COPY . .

RUN mkdir -p data/raw data/processed artifacts/embeddings artifacts/indexes .cache/huggingface

ENTRYPOINT ["sh", "scripts/docker-entrypoint.sh"]

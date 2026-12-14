FROM python:3.12-slim

WORKDIR /app

ENV PORT=8000

COPY requirements.txt .
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir -r requirements.txt

COPY config.py ./
COPY db/ ./db/
COPY orders/ ./orders/

CMD ["sh", "-c", "uvicorn orders.main:app --host 0.0.0.0 --port $PORT"]

FROM python:3.12-slim

WORKDIR /app

ENV PORT=8001

COPY requirements.txt .

RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir -r requirements.txt

COPY config.py ./
COPY db/ ./db/
COPY users/ ./users/

CMD ["sh", "-c", "uvicorn users.main:app --host 0.0.0.0 --port $PORT"]

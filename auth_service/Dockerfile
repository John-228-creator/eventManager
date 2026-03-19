FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    default-libmysqlclient-dev \
    libffi-dev \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt && pip show redis
COPY . .

RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

ENV AUTH_SERVICE_PORT=50051

EXPOSE 50051

CMD ["python", "-u", "server.py"]
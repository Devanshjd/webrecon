FROM python:3.12-slim

# System deps for cryptography/lxml wheels etc.
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps first for better layer caching
COPY pentora/api/requirements.txt /tmp/pentora-req.txt
COPY requirements.txt              /tmp/webrecon-req.txt
RUN pip install --no-cache-dir --upgrade pip \
 && pip install --no-cache-dir -r /tmp/pentora-req.txt -r /tmp/webrecon-req.txt

# Copy the whole repo (API needs the webrecon module at the repo root)
COPY . /app

# The FastAPI app lives under pentora/api and imports as `api.main`
WORKDIR /app/pentora

ENV PYTHONUNBUFFERED=1
ENV DEV_MODE=false

# Fly.io injects PORT
EXPOSE 8000
CMD ["sh", "-c", "uvicorn api.main:app --host 0.0.0.0 --port ${PORT:-8000}"]

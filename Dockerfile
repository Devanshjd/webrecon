FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir fastapi uvicorn[standard] pyyaml

COPY . /app/webrecon

ENV PYTHONUNBUFFERED=1
WORKDIR /work

# default: run CLI; override with: docker run ... webrecon scan ...
ENTRYPOINT ["python", "-m", "webrecon"]
CMD ["--help"]

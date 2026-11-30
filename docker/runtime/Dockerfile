# Runtime image used by the bot to execute Python uploads inside isolated containers.
FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg nodejs npm php-cli ca-certificates && rm -rf /var/lib/apt/lists/*
WORKDIR /workspace
CMD ["python", "--version"]

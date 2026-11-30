FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /opt/group-vps
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl ffmpeg nodejs npm php-cli && rm -rf /var/lib/apt/lists/*
ARG TARGETARCH=amd64
RUN case "$TARGETARCH" in amd64) CF_ARCH=amd64 ;; arm64) CF_ARCH=arm64 ;; *) echo "Unsupported TARGETARCH=$TARGETARCH"; exit 1 ;; esac \
 && curl -fsSL "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-${CF_ARCH}" -o /usr/local/bin/cloudflared \
 && chmod +x /usr/local/bin/cloudflared
COPY requirements-vps.txt ./requirements-vps.txt
RUN pip install --no-cache-dir -r requirements-vps.txt
COPY . .
RUN mkdir -p data upload_bots suspicious_files backups && chmod +x scripts/*.sh 2>/dev/null || true
CMD ["python", "app.py"]

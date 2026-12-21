# AI Video Studio - ek hi dabbe mein poori app (Hugging Face / Render ke liye)
FROM node:20-slim AS frontend
WORKDIR /build/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
      ffmpeg curl ca-certificates \
    && curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y --no-install-recommends nodejs \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY backend/ backend/
COPY --from=frontend /build/frontend/.next/standalone frontend/
COPY --from=frontend /build/frontend/.next/static frontend/.next/static
COPY start.sh start.sh
RUN chmod +x start.sh && mkdir -p storage/clips storage/audio storage/exports storage/uploads \
    && useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser
ENV PORT=7860 LOCAL_STORAGE_DIR=/app/storage PYTHONUNBUFFERED=1
EXPOSE 7860
CMD ["./start.sh"]

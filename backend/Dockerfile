# syntax=docker/dockerfile:1
# Lightweight backend image: python:3.11-alpine + venv, non-root, runtime deps only.
FROM python:3.11-alpine AS builder

WORKDIR /build
ENV PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM python:3.11-alpine AS runtime
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATABASE_URL=sqlite:///./data/aura.db

WORKDIR /app
COPY --from=builder /opt/venv /opt/venv
COPY app ./app
RUN addgroup -S aura && adduser -S -G aura aura \
    && mkdir -p /app/data && chown -R aura:aura /app
USER aura
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)" || exit 1
CMD ["sh", "-c", "python -m app.repositories.migrate && uvicorn app.main:app --host 0.0.0.0 --port 8000"]

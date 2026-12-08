FROM node:22-alpine AS web
WORKDIR /build
COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM python:3.10-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends libseccomp2 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY backend/requirements.lock backend/requirements.lock
RUN pip install --no-cache-dir -r backend/requirements.lock
COPY backend/ backend/
COPY --from=web /build/dist frontend/dist
RUN useradd -u 10001 -m app && mkdir /data && chown app /data
ENV PYTHONDONTWRITEBYTECODE=1 MINDDEBUGGER_DB=/data/sessions.sqlite AI_LEDGER=/data/openai-budget.sqlite
USER 10001
EXPOSE 8000
CMD ["python","-m","uvicorn","backend.api:app","--host","0.0.0.0","--port","8000","--no-access-log","--no-proxy-headers"]

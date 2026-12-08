# Single-service image for hosting (e.g. Render): builds the dashboard and serves it
# from the FastAPI backend on one URL. Local development still uses docker-compose.yml.

FROM node:22-alpine AS frontend
WORKDIR /frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    MARKET_RULES_PATH=/config/market_rules.json \
    STATIC_DIR=/app/static
WORKDIR /app
COPY backend/ ./
RUN pip install --no-cache-dir . && useradd --create-home appuser
COPY config/ /config/
COPY --from=frontend /frontend/dist /app/static
USER appuser
EXPOSE 8000
CMD ["sh", "-c", "python -m app.db.ensure_database && alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]

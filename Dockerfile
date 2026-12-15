FROM node:22-bookworm-slim AS frontend
WORKDIR /src
COPY frontend/inventario/package*.json ./
RUN npm ci --ignore-scripts
COPY frontend/inventario/ ./
RUN npm run build

FROM ghcr.io/astral-sh/uv:0.13.15 AS uv
FROM python:3.11-slim-bookworm

ENV DJANGO_SETTINGS_MODULE=config.settings.prod \
    PYTHONUNBUFFERED=1 \
    UV_PYTHON_DOWNLOADS=never \
    PATH="/app/.venv/bin:$PATH"
WORKDIR /app
COPY --from=uv /uv /usr/local/bin/uv
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev \
    && useradd --uid 10001 --create-home textil \
    && install -d -o textil -g textil /app/build/staticfiles /app/media
COPY apps/ apps/
COPY config/ config/
COPY templates/ templates/
COPY static/ static/
COPY manage.py ./
COPY scripts/docker-entrypoint.sh /usr/local/bin/docker-entrypoint
RUN chmod 755 /usr/local/bin/docker-entrypoint
COPY --from=frontend /src/dist/ frontend/inventario/dist/

USER textil
EXPOSE 8000
ENTRYPOINT ["docker-entrypoint"]
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--access-logfile", "-"]

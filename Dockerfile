FROM node:22-slim AS assets

WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY assets ./assets
COPY templates ./templates
COPY apps ./apps
RUN mkdir -p static/css static/js && npm run build


FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY manage.py ./
COPY config ./config
COPY apps ./apps
COPY templates ./templates
COPY static ./static
COPY --from=assets /app/static/css/app.css ./static/css/app.css
COPY --from=assets /app/static/js/app.js ./static/js/app.js

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health/')"

CMD ["sh", "-c", "uv run --no-sync python manage.py migrate --settings=config.settings.prod && uv run --no-sync python manage.py collectstatic --noinput --settings=config.settings.prod && uv run --no-sync gunicorn config.wsgi:application --bind 0.0.0.0:8000"]

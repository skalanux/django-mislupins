.PHONY: setup install db migrate seed assets dev test lint format check etl

setup: install db migrate seed assets

install:
	uv sync
	npm install

db:
	docker compose up -d --wait db mailpit

migrate:
	uv run python manage.py migrate

seed:
	uv run python manage.py seed_demo

assets:
	npm run build

dev:
	uv run python manage.py runserver 8001

test:
	uv run pytest

lint:
	uv run ruff check .

format:
	uv run ruff format .

check:
	uv run python manage.py check

etl:
	uv run python manage.py import_legacy $(ARGS)

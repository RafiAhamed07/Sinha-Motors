PYTHON ?= .venv/Scripts/python
PIP ?= .venv/Scripts/pip
MANAGE ?= $(PYTHON) manage.py
TAILWIND_BIN ?= ./bin/tailwindcss.exe

.PHONY: help install dev migrate run css css-watch test lint format check

help:
	@echo "Available commands:"
	@echo "  make install     - Install development dependencies"
	@echo "  make migrate     - Run database migrations"
	@echo "  make run         - Run Django development server"
	@echo "  make css         - Build Tailwind CSS"
	@echo "  make css-watch   - Watch and build Tailwind CSS"
	@echo "  make test        - Run test suite"
	@echo "  make lint        - Run linters (ruff, black, djlint)"
	@echo "  make format      - Run formatters"
	@echo "  make check       - Run Django deploy checks"

install:
	$(PIP) install -r requirements/dev.txt

migrate:
	$(MANAGE) migrate

run:
	$(MANAGE) runserver 0.0.0.0:8000

css:
	$(TAILWIND_BIN) -i ./static/css/src/input.css -o ./static/css/dist/styles.css --minify

css-watch:
	$(TAILWIND_BIN) -i ./static/css/src/input.css -o ./static/css/dist/styles.css --watch

test:
	$(PYTHON) -m pytest

lint:
	$(PYTHON) -m ruff check .
	$(PYTHON) -m black --check .
	$(PYTHON) -m djlint templates/

format:
	$(PYTHON) -m ruff check --fix .
	$(PYTHON) -m black .
	$(PYTHON) -m djlint --reformat templates/

check:
	$(MANAGE) check --deploy --settings=config.settings.prod

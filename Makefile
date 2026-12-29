.PHONY: install migrate seed api ui test

install:
	poetry install --no-root

migrate:
	poetry run alembic -c app/alembic.ini upgrade head

# Demo data for December 2020, so no AEMET token is needed
seed: migrate
	poetry run python -m app.scripts.seed_demo

# API on http://localhost:8000
api: migrate
	poetry run uvicorn app.main:app --host 127.0.0.1 --port 8000

# UI on http://localhost:8001 (needs the API running)
ui:
	poetry run streamlit run ui/app.py --server.port 8001

test:
	poetry run pytest

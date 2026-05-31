.PHONY: install dev test eval lint typecheck

install:
	uv sync --all-extras

dev:
	uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

test:
	uv run pytest tests/ -v

eval:
	uv run python -m eval.runner --golden eval/golden_set.jsonl

eval-mock:
	uv run python -m eval.runner --mock

lint:
	uv run ruff check app eval tests

typecheck:
	uv run ruff check app eval --select I

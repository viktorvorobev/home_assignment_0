type-check:
	uv run mypy src/monitor

lint:
	uv run ruff check src

style-check:
	uv run ruff format --check src

test:
	uv run pytest src/tests --cov=monitor --cov-report=html && coverage report --fail-under=80

type-check:
	mypy src/monitor

lint:
	ruff check src

style-check:
	ruff format --check src

test:
	pytest src/tests --cov=monitor --cov-report=html && coverage report --fail-under=80

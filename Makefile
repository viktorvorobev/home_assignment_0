type-check:
	mypy src/monitor

lint:
	pylint src

style-check:
	flake8 src

test:
	pytest src/tests --cov=monitor --cov-report=html && coverage report --fail-under=80

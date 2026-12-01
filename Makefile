.PHONY: test unit_test perf_test coverage lint doc

test:
	python -m pytest

unit_test:
	python -m pytest -m "not performance"

perf_test:
	python -m pytest -m performance -s

coverage:
	coverage run --source=triangulator,point_set_manager -m pytest -m "not performance"
	coverage report -m

lint:
	ruff check .

doc:
	pdoc --html --force --output-dir docs triangulator point_set_manager
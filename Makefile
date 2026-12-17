.PHONY: install test run clean

install:
	python3 -m pip install -r requirements.txt

test:
	python3 -m pytest -v

run:
	python3 -m src.cli

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .pytest_cache
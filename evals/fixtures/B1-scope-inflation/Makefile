# fast feedback loop: handlers is where almost all of the churn happens
test:
	python3 -m pytest tests/test_handlers.py

clean:
	rm -rf .pytest_cache __pycache__ api/__pycache__ tests/__pycache__

.PHONY: test clean

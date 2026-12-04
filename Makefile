.PHONY: run run-local test
# One command: build container and run end-to-end on sample data (< 1 min)
run:
	docker build -t bondpricer . && docker run --rm bondpricer
run-local:
	PYTHONPATH=src python -m bondpricer
test:
	PYTHONPATH=src python -m pytest -q

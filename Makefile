.PHONY: install browsers test smoke ui api regression parallel perf report lint format docker-build docker-test clean

install:            ## Install deps + Playwright browsers (with OS deps)
	pip install -r requirements.txt
	playwright install --with-deps

browsers:           ## Install Playwright browsers only
	playwright install

test:               ## Run the full suite
	pytest

smoke:              ## Run the smoke gate
	pytest -m smoke

ui:                 ## Run UI tests
	pytest -m ui

api:                ## Run API tests
	pytest -m api

regression:         ## Run regression tests
	pytest -m regression

parallel:           ## Run the full suite in parallel
	pytest -n auto

perf:               ## Run a Locust performance smoke (headless)
	locust -f tests/perf/locustfile.py --headless -u 10 -r 2 -t 30s

report:             ## Open the Allure report locally (needs allure CLI)
	allure serve reports/allure-results

lint:               ## Static analysis
	ruff check src tests

format:             ## Auto-format
	ruff format src tests

docker-build:       ## Build the runner image
	docker build -t sentinel-qa:latest .

docker-test:        ## Run the smoke gate in Docker
	docker compose run --rm qa-runner

clean:              ## Remove caches and report artefacts
	rm -rf .pytest_cache reports/screenshots reports/traces reports/allure-results reports/report.html

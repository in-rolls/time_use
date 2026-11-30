.PHONY: all analysis prepare published estimates figures tables paper check ci-docker

all: paper

analysis: figures tables

prepare:
	uv run scripts/01_prepare_diaries.py

published:
	python3 scripts/02_published.py

estimates: prepare
	uv run scripts/03_estimate_diaries.py

figures: estimates
	uv run scripts/04_figures.py

tables: published estimates
	python3 scripts/05_tables.py

paper: analysis
	cd ms && latexmk -xelatex -halt-on-error -interaction=nonstopmode main.tex

check: prepare
	PYTHONPATH=scripts python3 -m unittest discover -s tests
	python3 scripts/02_published.py --check
	uv run scripts/03_estimate_diaries.py --check
	python3 scripts/05_tables.py --check
	black --check scripts tests
	isort --profile black --check-only scripts tests
	flake8 scripts tests

ci-docker:
	docker run --rm -v "$(CURDIR):/src:ro" python:3.13-slim sh -ec 'apt-get update -qq && apt-get install -qy --no-install-recommends make && cp -R /src /work && cd /work && pip install -q uv black isort flake8 && make check'

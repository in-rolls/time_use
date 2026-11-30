.PHONY: build check ci-docker

build:
	python3 analyze.py

check:
	python3 analyze.py --check
	python3 -m unittest discover -s tests

ci-docker:
	docker run --rm -v "$(CURDIR):/work:ro" -w /work python:3.13-slim sh -ec 'python3 analyze.py --check && python3 -m unittest discover -s tests'

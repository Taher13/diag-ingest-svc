PYTHON ?= python3.11
VENV ?= .venv
BIN := $(VENV)/bin
BASE ?= origin/main
SEC_EVIDENCE ?= $(firstword $(wildcard ../security-remediation/tools/sec-evidence/sec_evidence.py) .sec-evidence-tool/tools/sec-evidence/sec_evidence.py)

.PHONY: install run test lint docker sec-evidence

$(BIN)/python:
	$(PYTHON) -m venv $(VENV)

install: $(BIN)/python
	$(BIN)/pip install -q -r requirements-dev.txt

run: install
	$(BIN)/uvicorn app.main:app --host 0.0.0.0 --port 8083

test: install
	$(BIN)/pytest -q

lint: install
	$(BIN)/ruff check .
	$(BIN)/ruff format --check .

docker:
	docker build -t diag-ingest-svc:local .

sec-evidence:
	@test -f $(SEC_EVIDENCE) || git clone -q --depth 1 https://github.com/Taher13/security-remediation .sec-evidence-tool
	python3 $(SEC_EVIDENCE) --base $(BASE)

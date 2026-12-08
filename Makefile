.PHONY: install run test clean

PYTHON := python3
PIP := $(PYTHON) -m pip

run:
	$(PYTHON) pac-man.py config.json

install:
	@echo "installing requirements"
	$(PIP) install -r requirements.txt

test:
	$(PYTHON) -m pytest


#/usr/bin/python3 -m virtualenv .venv
clean:
	find . -type d -name "__pycache__" -exec rm -r {} +

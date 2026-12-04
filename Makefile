.PHONY: run test clean

run:
	python3 pac-man.py

test:
	python3 -m pytest tests/

clean:
	rm -rf __pycache__ .pytest_cache

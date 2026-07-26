.PHONY: dev-api dev-web test build install run

dev-api:
	cd backend && uvicorn squatproof.main:app --reload

dev-web:
	cd frontend && npm run dev

test:
	pytest

build:
	cd frontend && npm run build

install: build
	python -m pip install .

run:
	squatproof

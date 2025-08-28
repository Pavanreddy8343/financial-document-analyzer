.PHONY: run dev worker docker

dev:
	uvicorn main:app --reload --port 8000

worker:
	python worker.py

docker:
	docker build -t fda:latest .

run:
	docker run --env-file .env -p 8000:8000 fda:latest

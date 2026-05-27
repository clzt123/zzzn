.PHONY: infra-up infra-down db-init seed-data load-knowledge graph-sync api-dev worker-dev web-dev test lint
.PHONY: staging-up staging-down frontend-build frontend-dev

infra-up:
	docker-compose -f infra/docker-compose.yml up -d postgres neo4j milvus redis

infra-down:
	docker-compose -f infra/docker-compose.yml down

staging-up:
	docker-compose -f production/staging/docker-compose.staging.yml up -d

staging-down:
	docker-compose -f production/staging/docker-compose.staging.yml down

db-init:
	alembic upgrade head

seed-data:
	python scripts/seed_data.py

load-knowledge:
	python scripts/load_knowledge.py

graph-sync:
	python scripts/sync_graph.py

api-dev:
	uvicorn apps.api.main:app --reload --host 0.0.0.0 --port 8000

worker-dev:
	celery -A apps.worker.celery_app worker --loglevel=info --concurrency=4

frontend-dev:
	cd frontend && npm run dev

frontend-build:
	cd frontend && npm run build

web-dev:
	cd frontend && npm run dev

test-unit:
	pytest tests/unit -v --cov

test-integration:
	pytest tests/integration -v

test-security:
	pytest tests/security -v

lint:
	ruff check .
	mypy .

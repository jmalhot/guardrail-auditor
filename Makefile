.PHONY: install run test start clean \
        docker-build docker-up docker-down docker-logs docker-restart \
        k8-apply k8-delete k8-status k8-port-forward

IMAGE_NAME ?= guardrail-auditor
IMAGE_TAG ?= latest
K8_NAMESPACE ?= guardrail-auditor

install:
	uv sync --group dev

start:
	./scripts/start.sh

run:
	uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

test:
	uv run pytest -v

clean:
	rm -rf .pytest_cache __pycache__ app/__pycache__ tests/__pycache__
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

# --- Docker ---
docker-build:
	docker compose build

docker-up:
	docker compose up -d --build

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f app

docker-restart:
	docker compose down && docker compose up -d --build

# --- Kubernetes ---
k8-apply:
	@test -f k8/secret.yaml || (echo "Create k8/secret.yaml from k8/secret.yaml.example first" && exit 1)
	kubectl apply -f k8/namespace.yaml
	kubectl apply -f k8/configmap.yaml
	kubectl apply -f k8/secret.yaml
	kubectl apply -f k8/pvc.yaml
	kubectl apply -f k8/deployment.yaml
	kubectl apply -f k8/service.yaml
	kubectl apply -f k8/ingress.yaml

k8-delete:
	kubectl delete -f k8/ingress.yaml --ignore-not-found
	kubectl delete -f k8/service.yaml --ignore-not-found
	kubectl delete -f k8/deployment.yaml --ignore-not-found
	kubectl delete -f k8/pvc.yaml --ignore-not-found
	kubectl delete -f k8/secret.yaml --ignore-not-found
	kubectl delete -f k8/configmap.yaml --ignore-not-found
	kubectl delete -f k8/namespace.yaml --ignore-not-found

k8-status:
	kubectl get all,pvc,ingress -n $(K8_NAMESPACE)

k8-port-forward:
	kubectl port-forward -n $(K8_NAMESPACE) svc/guardrail-auditor 8000:80

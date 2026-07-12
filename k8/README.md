# Kubernetes manifests for Guardrail Auditor
#
# Prerequisites:
#   - kubectl configured for your cluster
#   - Docker image built and available to the cluster:
#       docker build -t guardrail-auditor:latest .
#       # For minikube/kind: load image into cluster
#       minikube image load guardrail-auditor:latest
#       kind load docker-image guardrail-auditor:latest
#
# Deploy:
#   cp secret.yaml.example secret.yaml   # edit SECRET_KEY
#   kubectl apply -f namespace.yaml
#   kubectl apply -f configmap.yaml
#   kubectl apply -f secret.yaml
#   kubectl apply -f pvc.yaml
#   kubectl apply -f deployment.yaml
#   kubectl apply -f service.yaml
#   kubectl apply -f ingress.yaml
#
# Or use Makefile: make k8-apply
#
# Local access (without ingress):
#   kubectl port-forward -n guardrail-auditor svc/guardrail-auditor 8000:80
#
# Teardown:
#   make k8-delete

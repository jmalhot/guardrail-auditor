# prompts.md — `k8/`

> **Vibe Coding Audit Log** · Folder: `k8/`  
> **Master log:** [../prompts.md](../prompts.md)  
> **Agent guide:** [../AGENTS.md](../AGENTS.md)

## Scope

Kubernetes deployment manifests for production-style orchestration.

## Prompts affecting this folder

### Turn 6 — Docker & Kubernetes
> add Docker and K8s

**Agent action:** Created full K8s manifest set:
- `namespace.yaml` — isolated namespace
- `configmap.yaml` — non-sensitive env vars
- `secret.yaml.example` — secret template (gitignored copy)
- `pvc.yaml` — persistent SQLite data volume
- `deployment.yaml` — app deployment with probes
- `service.yaml` — ClusterIP service
- `ingress.yaml` — nginx ingress for `guardrail.local`
- `README.md` — deploy instructions

## Makefile targets

`make k8-apply` · `make k8-delete` · `make k8-status` · `make k8-port-forward`

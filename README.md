# Agentic Platform

This repository contains a reference implementation scaffold for an AI platform with a control plane and runtime engine. It includes minimal FastAPI services and Terraform modules that can be extended for multi-cloud deployments.

## Structure
- `control_plane/api`: Control plane FastAPI service.
- `runtime/agent`: Runtime FastAPI service.
- `infra`: Terraform deployment scaffolding.
- `docs`: Architecture and design documents.

## Local Development
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn control_plane.api.main:app --reload --port 8000
uvicorn runtime.agent.main:app --reload --port 8001
```

## Terraform (Scaffold)
```bash
cd infra
terraform init
terraform plan -var environment=dev -var tenant_mode=single-tenant
```

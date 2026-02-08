from fastapi import FastAPI

app = FastAPI(title="Agentic Platform Control Plane", version="0.1.0")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "control-plane"}


@app.get("/capabilities")
def capabilities() -> dict:
    return {
        "agent_studio": True,
        "workflow_designer": True,
        "prompt_manager": True,
        "model_router": True,
        "asset_catalog": True,
        "observability": True,
        "tenancy_modes": ["single-tenant", "multi-tenant"],
    }

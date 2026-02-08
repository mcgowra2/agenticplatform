from fastapi import FastAPI

app = FastAPI(title="Agentic Platform Runtime", version="0.1.0")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "runtime"}


@app.get("/features")
def features() -> dict:
    return {
        "guardrails": ["prompt-injection", "content-safety", "pii-redaction"],
        "memory": ["session", "checkpoint"],
        "observability": ["langfuse", "opentelemetry"],
        "model_routing": ["litellm"],
    }

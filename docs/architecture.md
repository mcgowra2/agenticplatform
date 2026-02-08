# Architecture Diagram

```mermaid
flowchart TB
  subgraph ControlPlane[Control Plane]
    CP_UI[React UI]\nAgent Studio & Workflow Designer
    CP_API[Python API (FastAPI)]
    CP_PROMPT[Prompt Manager\n(Langfuse + Dympy + Promptfoo)]
    CP_MODEL[Model Router Console\n(LiteLLM)]
    CP_GOV[Governance & Policy]
    CP_OBS[Observability Console]
  end

  subgraph Runtime[Runtime Engine]
    RT_API[Runtime API (FastAPI)]
    RT_EXEC[Agent Runtime\nLangChain + LiteLLM]
    RT_GUARD[Guardrails\nBedrock / NeMo]
    RT_MEM[Memory + Checkpointing\nRedis/Postgres]
    RT_VEC[Vector Store\npgvector/Qdrant]
    RT_OBS[Langfuse/Datadog/Otel]
  end

  subgraph DataPlane[Data & Storage]
    DB[(Postgres)]
    OBJ[(S3 / Azure Blob / GCS)]
  end

  CP_UI --> CP_API
  CP_API --> CP_PROMPT
  CP_API --> CP_MODEL
  CP_API --> CP_GOV
  CP_API --> CP_OBS
  CP_API --> DB

  CP_API --> RT_API
  RT_API --> RT_EXEC
  RT_EXEC --> RT_GUARD
  RT_EXEC --> RT_MEM
  RT_EXEC --> RT_VEC
  RT_EXEC --> RT_OBS
  RT_MEM --> DB
  RT_EXEC --> OBJ
```

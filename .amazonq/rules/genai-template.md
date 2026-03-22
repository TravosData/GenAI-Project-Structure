# GenAI Project Template Rules

## Architecture
This project uses a 12-layer architecture with strict downward-only dependencies:

1. API (src/api/) -- FastAPI endpoints, middleware, schemas, streaming
2. Guardrails (src/guardrails/) -- Input/output validation, safety, tool security
3. Agents (src/agents/) -- Multi-agent orchestration, state machines, HITL
4. Protocols (src/protocols/) -- MCP and A2A interoperability
5. Prompts (src/prompts/) -- Versioned templates, chains, registry
6. Cache (src/cache/) -- Exact, semantic, and prompt-level caching
7. RAG (src/rag/) -- Ingestion, chunking, retrieval, reranking, query engine
8. Core (src/core/) -- LLM abstraction, factory, gateway (routing, fallback, circuit breaker)
9. Processing (src/processing/) -- Text, image, audio (voice AI), video
10. Observability (src/observability/) -- Tracing, token/cost tracking, dashboards
11. Feedback (src/feedback/) -- User feedback, annotation, dataset building
12. Storage (src/storage/) -- Persistence with pluggable backends

Never import a higher layer from a lower one.

## Code Conventions
- Python >= 3.10, modern type hints (X | None, list[dict])
- Async for I/O, docstrings on everything, dataclasses for schemas
- Config in config/*.yaml, never hardcoded
- Abstract methods use Ellipsis; stubs use raise NotImplementedError

## Key Commands
- make test, make lint, make serve, make eval-gate

# AGENTS.md -- Guidelines for AI Coding Agents

This file provides context for AI coding agents (GitHub Copilot, Copilot Workspace, and similar tools) working in the GenAI Project Template.

## Project Description

A universal, production-ready project template for building Generative AI applications. Most Python files are stubs (`raise NotImplementedError`) that developers implement for their specific use case. The template provides structure, not runtime code.

## Architecture Summary

12-layer architecture with strict downward-only dependencies:

1. **API** (`src/api/`) -- FastAPI endpoints, middleware, schemas, streaming
2. **Guardrails** (`src/guardrails/`) -- Input/output validation, safety, tool security
3. **Agents** (`src/agents/`) -- Multi-agent orchestration, state machines, HITL
4. **Protocols** (`src/protocols/`) -- MCP and A2A interoperability
5. **Prompts** (`src/prompts/`) -- Versioned templates, chains, registry
6. **Cache** (`src/cache/`) -- Exact, semantic, and prompt-level caching
7. **RAG** (`src/rag/`) -- Ingestion, chunking, retrieval, reranking, query engine
8. **Core** (`src/core/`) -- LLM client abstraction, factory, gateway (routing, fallback, circuit breaker)
9. **Processing** (`src/processing/`) -- Text, image, audio (voice AI), video pipelines
10. **Observability** (`src/observability/`) -- Tracing, token/cost tracking, dashboards
11. **Feedback** (`src/feedback/`) -- User feedback, annotation, dataset building
12. **Storage** (`src/storage/`) -- Persistence with pluggable backend adapters

## Coding Guidelines

### Language and Style
- Python >= 3.10
- Modern type hints: `X | None` not `Optional[X]`, `list[dict]` not `List[Dict]`
- Async functions for all I/O-bound operations
- Docstrings on all modules, classes, and public methods
- No comments that merely narrate what code does

### Patterns
- New LLM providers: subclass `BaseLLM` from `src/core/base_llm.py`, register via `register_provider()` in `model_factory.py`
- All config in `config/*.yaml` -- never hardcode model names, thresholds, or API keys
- Abstract methods use `...` (Ellipsis); stub implementations use `raise NotImplementedError`
- Dataclasses for API schemas (framework-agnostic, no Pydantic BaseModel)
- Absolute imports within src: `from src.core.base_llm import BaseLLM`

### Dependency Rules
- Lower layers must NOT import from higher layers
- `src/core/` must not import from `src/api/`, `src/agents/`, or `src/guardrails/`
- Use dependency injection or events to communicate upward

### Testing
- Unit tests in `tests/unit/test_<module>.py`
- Async tests with `@pytest.mark.asyncio`
- Mock external APIs -- never call real LLM providers in tests
- Run: `make test` (unit), `make test-all` (full with coverage)

### Configuration
- `config/models.yaml` -- LLM providers and parameters
- `config/rag.yaml` -- RAG pipeline settings
- `config/cache.yaml` -- Cache tiers and TTL
- `config/routing.yaml` -- Routing strategy, fallback chain, circuit breaker
- `config/guardrails.yaml` -- Input/output validation rules
- `config/security.yaml` -- OWASP-aligned security policies
- `config/protocols.yaml` -- MCP and A2A configuration
- `config/checkpoint.yaml` -- Local checkpoint settings

### Files to Never Modify Without Care
- `.gitkeep` files (preserve directory structure)
- `src/common/checkpoint_manager.py` (complex snapshot/rollback logic)
- `.gitignore` entries for `.checkpoints/` and `data/`

## Common Tasks

| Task | Command |
|---|---|
| Install dependencies | `make install` or `make install-all` |
| Start API server | `make serve` |
| Run unit tests | `make test` |
| Lint and type check | `make lint` |
| Auto-format code | `make format` |
| Run evaluation | `make eval` |
| Run eval with quality gate | `make eval-gate` |
| Create local checkpoint | `make checkpoint MSG="description"` |
| Rollback to checkpoint | `make checkpoint-rollback CP=CP-003` |

## Documentation

- `docs/architecture.md` -- Full architecture guide with data flow diagrams
- `docs/api-reference.md` -- API endpoint reference with curl examples
- `docs/onboarding.md` -- Developer onboarding and first-task walkthrough

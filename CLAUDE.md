# CLAUDE.md

GenAI Project Template -- universal, production-ready scaffold for any Generative AI application.

## Architecture

12-layer architecture with strict downward-only dependencies:

```
API (src/api/) -> Guardrails (src/guardrails/) -> Agents (src/agents/)
-> Protocols (src/protocols/) -> Prompts (src/prompts/) -> Cache (src/cache/)
-> RAG (src/rag/) -> Core (src/core/) -> Processing (src/processing/)
-> Observability (src/observability/) -> Feedback (src/feedback/) -> Storage (src/storage/)
```

Never import a higher layer from a lower one. Use dependency injection to communicate upward.

## Key Interfaces

- `BaseLLM` (src/core/base_llm.py) -- abstract interface all LLM providers implement
- `register_provider()` / `create_client()` (src/core/model_factory.py) -- factory functions (not a class)
- `BaseAgent` (src/agents/base_agent.py) -- abstract agent with `run()` and `plan()`
- `BaseStore` (src/storage/base_store.py) -- abstract storage with `get/set/delete/exists`
- `FallbackChain` (src/core/gateway/fallback.py) -- alias: `FallbackManager`

## Commands

```sh
make install          # core deps
make install-all      # all optional deps
make serve            # API at localhost:8000
make test             # unit tests
make test-all         # full coverage
make lint             # ruff + mypy
make format           # auto-format
make eval             # offline evaluation
make eval-gate        # eval with CI/CD quality gate
make mcp-serve        # start MCP server
make checkpoint MSG="msg"       # local snapshot
make checkpoint-rollback CP=ID  # rollback
make clean            # remove caches (cross-platform)
make docker-build / docker-up / docker-down
```

## Code Conventions

- Python >= 3.10. Modern type hints: `X | None`, `list[dict]`
- Async by default for I/O operations
- Abstract methods use `...` (Ellipsis); stubs use `raise NotImplementedError`
- Dataclasses for schemas (no Pydantic BaseModel)
- Absolute imports: `from src.core.base_llm import BaseLLM`
- All config in `config/*.yaml` -- never hardcode model names, thresholds, or keys
- Scripts outside src/ add project root to sys.path

## Do Not Modify

- `.gitkeep` files (preserve directory structure)
- `.gitignore` entries for `.checkpoints/` and `data/`
- `src/common/checkpoint_manager.py` without understanding full snapshot/rollback logic

## Config Files

@config/models.yaml
@config/routing.yaml
@config/security.yaml

## Docs

@docs/architecture.md
@docs/api-reference.md
@docs/onboarding.md

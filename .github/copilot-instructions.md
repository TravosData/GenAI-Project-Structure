# GitHub Copilot Instructions

This is a GenAI project template with 12-layer architecture. Most files are stubs for developers to implement.

## Architecture Rules

Layers depend downward only: API -> Guardrails -> Agents -> Protocols -> Prompts -> Cache -> RAG -> Core -> Processing -> Observability -> Feedback -> Storage. Never import a higher layer from a lower one.

## Code Style

- Python >= 3.10 with modern type hints (`X | None`, `list[dict]`)
- Async by default for I/O operations
- Docstrings on all modules, classes, and public methods
- Abstract methods use `...` (Ellipsis); stubs use `raise NotImplementedError`
- Dataclasses for schemas (not Pydantic BaseModel)
- Absolute imports: `from src.core.base_llm import BaseLLM`

## Key Patterns

- New LLM provider: subclass `BaseLLM` (src/core/base_llm.py), register in model_factory.py
- New endpoint: add schema in src/api/schemas.py, handler in src/api/routes.py
- New agent tool: implement in src/agents/tools/, register in src/guardrails/tool_validator.py
- All config in config/*.yaml -- never hardcode model names, thresholds, or API keys

## Commands

- `make test` -- unit tests
- `make lint` -- ruff + mypy
- `make serve` -- API at localhost:8000
- `make eval-gate` -- eval with quality gate

## Do Not Modify

- `.gitkeep` files (preserve directory structure)
- `src/common/checkpoint_manager.py` without understanding snapshot/rollback logic

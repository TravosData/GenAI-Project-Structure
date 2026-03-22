---
paths: ["**/*.py", "config/**/*.yaml"]
---

# GenAI Project Template Rules

## Architecture
12-layer architecture with strict downward-only dependencies:
API -> Guardrails -> Agents -> Protocols -> Prompts -> Cache -> RAG -> Core -> Processing -> Observability -> Feedback -> Storage

Never import a higher layer from a lower one.

## Code Conventions
- Python >= 3.10 with modern type hints (X | None, list[dict])
- Async by default for I/O operations
- Docstrings on modules, classes, and public methods
- Abstract methods use ... (Ellipsis); stubs use raise NotImplementedError
- Dataclasses for schemas, not Pydantic BaseModel
- Absolute imports: from src.core.base_llm import BaseLLM
- All config in config/*.yaml -- never hardcode values

## Key Patterns
- New LLM provider: subclass BaseLLM, register in model_factory.py, add config in models.yaml
- New endpoint: schema in src/api/schemas.py, handler in src/api/routes.py
- New tool: implement in src/agents/tools/, register in src/guardrails/tool_validator.py

## Commands
- make test / make test-all -- run tests
- make lint / make format -- code quality
- make serve -- API at localhost:8000
- make eval-gate -- evaluation with quality gate
- make checkpoint MSG="msg" -- local snapshot

## Do Not Modify
- .gitkeep files, src/common/checkpoint_manager.py, .gitignore checkpoint entries

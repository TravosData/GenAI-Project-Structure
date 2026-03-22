# GenAI Project Template Rules

## Architecture
12-layer architecture. Layers depend downward only:
API -> Guardrails -> Agents -> Protocols -> Prompts -> Cache -> RAG -> Core -> Processing -> Observability -> Feedback -> Storage

Never import a higher layer from a lower one. All config in config/*.yaml.

## Code Style
- Python >= 3.10 with modern type hints (X | None, list[dict])
- Async by default for I/O operations
- Docstrings on modules, classes, and public methods
- Abstract methods use ... (Ellipsis); stubs use raise NotImplementedError
- Dataclasses for schemas, not Pydantic BaseModel
- Absolute imports: from src.core.base_llm import BaseLLM

## Patterns
- New LLM provider: subclass BaseLLM (src/core/base_llm.py), register in model_factory.py
- New endpoint: schema in src/api/schemas.py, handler in src/api/routes.py
- New tool: implement in src/agents/tools/, register in src/guardrails/tool_validator.py

## Commands
make test | make lint | make serve | make eval-gate | make checkpoint MSG="msg"

---
name: genai-template-rules
globs: ["**/*.py", "config/**/*.yaml"]
alwaysApply: true
description: Architecture and coding rules for the GenAI project template
---

# GenAI Project Template Rules

## Architecture
12-layer architecture with strict downward-only dependencies:
API (src/api/) -> Guardrails -> Agents -> Protocols -> Prompts -> Cache -> RAG -> Core -> Processing -> Observability -> Feedback -> Storage (src/storage/)

Never import a higher layer from a lower one.

## Code Conventions
- Python >= 3.10, modern type hints (X | None, list[dict])
- Async by default for I/O
- Docstrings on modules, classes, public methods
- Abstract methods: ... (Ellipsis); stubs: raise NotImplementedError
- Dataclasses for schemas (not Pydantic BaseModel)
- Absolute imports: from src.core.base_llm import BaseLLM
- Config in config/*.yaml, never hardcoded

## Patterns
- New provider: subclass BaseLLM, register in model_factory.py
- New endpoint: schema in schemas.py, handler in routes.py
- New tool: implement in src/agents/tools/, register in tool_validator.py

## Commands
make test | make lint | make serve | make eval-gate | make checkpoint MSG="msg"

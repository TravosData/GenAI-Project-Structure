---
name: code-review
description: Review code for architecture compliance, security, and conventions. Use when asked to review, audit, or check code quality.
allowed-tools: Bash, Read
---

# Code Review Skill

Review code against the GenAI template standards:

## Architecture Compliance
- Verify layer dependencies flow downward only (API -> Guardrails -> Agents -> ... -> Storage)
- Check that no lower layer imports from a higher layer
- Ensure new files are placed in the correct layer directory

## Code Conventions
- Python >= 3.10 type hints (X | None, list[dict])
- Async for I/O operations
- Docstrings on modules, classes, and public methods
- Abstract methods use ... (Ellipsis); stubs use raise NotImplementedError
- Dataclasses for schemas, not Pydantic BaseModel
- Absolute imports: from src.core.base_llm import BaseLLM

## Security (OWASP LLM Top 10)
- No hardcoded API keys, model names, or thresholds
- All config in config/*.yaml
- Input validation via guardrails layer
- Tool calls go through src/guardrails/tool_validator.py

## Config-Over-Code
- Parameters belong in config/*.yaml, not Python code
- Provider settings in config/models.yaml
- Security policies in config/security.yaml

Run `make lint` after review to catch automated issues.

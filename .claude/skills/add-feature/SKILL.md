---
name: add-feature
description: Add a new feature to the GenAI template following the layered architecture. Use when asked to add an endpoint, provider, tool, agent, or module.
allowed-tools: Bash, Read, Write
---

# Add Feature Skill

Follow the correct pattern based on feature type:

## New LLM Provider
1. Create `src/core/<provider>_client.py` implementing `BaseLLM`
2. Register in `src/core/model_factory.py` via `register_provider()`
3. Add config block in `config/models.yaml`
4. Optionally add to fallback chain in `config/routing.yaml`

## New API Endpoint
1. Add schema in `src/api/schemas.py` (use @dataclass)
2. Add async handler in `src/api/routes.py`
3. Add prompt template in `src/prompts/templates/` if needed
4. Write test in `tests/unit/test_<endpoint>.py`

## New Agent Tool
1. Implement in `src/agents/tools/<tool_name>.py`
2. Register security policy in `src/guardrails/tool_validator.py`
3. Add to agent config in `config/agents/<agent>.yaml`

## New Storage Backend
1. Implement `BaseStore` in `src/storage/adapters/<backend>.py`

## New Evaluation Metric
1. Create in `evaluation/offline/metrics/<metric>.py`
2. Add threshold in `evaluation/offline/eval_gate.py`

Always run `make lint` and `make test` after adding a feature.

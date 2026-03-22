---
name: refactor
description: Refactor code while preserving architecture constraints. Use when asked to refactor, restructure, clean up, or reorganize code.
allowed-tools: Bash, Read, Write
---

# Refactor Skill

Before any refactoring:

1. Create a checkpoint: `python scripts/checkpoint.py create "Before refactoring"`
2. Understand the current layer placement of the code being refactored
3. Run `make test` to establish the baseline

During refactoring:

- Maintain layer dependency rules (never import upward)
- Keep config in config/*.yaml (don't move config into code)
- Preserve all abstract interfaces (BaseLLM, BaseAgent, BaseStore)
- Keep module docstrings and class docstrings
- Use absolute imports within src/

After refactoring:

1. Run `make lint` to check for issues
2. Run `make test` to verify nothing broke
3. If tests pass, the refactor is complete
4. If tests fail, review changes or rollback: `python scripts/checkpoint.py rollback <ID>`

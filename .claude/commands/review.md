---
description: Review code changes for quality, security, and architecture compliance
allowed-tools: Bash, Read
---

Review the current uncommitted changes:

1. Run `git diff` to see all changes
2. Check each change against:
   - Architecture layer dependency rules (no upward imports)
   - Code conventions (type hints, async, docstrings)
   - Security (no hardcoded secrets, no injection vectors)
   - Config-over-code principle (no hardcoded model names or thresholds)
3. Run `make lint` to check for linting issues
4. Summarize findings as PASS, WARN, or FAIL per category

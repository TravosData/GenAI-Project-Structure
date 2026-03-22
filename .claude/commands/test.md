---
description: Run the test suite
allowed-tools: Bash, Read
---

Run the appropriate test command based on scope:

- Unit tests only: `make test`
- All tests with coverage: `make test-all`
- Integration tests: `make test-integration`
- E2E tests: `make test-e2e`

If $ARGUMENTS specifies a scope (unit, integration, e2e, all), run that scope.
Otherwise run unit tests.

Report results including any failures and suggest fixes.

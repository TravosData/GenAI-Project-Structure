# Developer Onboarding Guide

Welcome to the GenAI Project Template. This guide walks you through everything you need to go from zero to productive: environment setup, project orientation, development workflow, how to add new features, testing, and your first task.

---

## Table of Contents

- [Prerequisites](#prerequisites)
- [Environment Setup](#environment-setup)
- [Project Tour](#project-tour)
- [Development Workflow](#development-workflow)
- [How to Add a New Feature](#how-to-add-a-new-feature)
- [Testing Guide](#testing-guide)
- [Common Pitfalls](#common-pitfalls)
- [First Task Walkthrough](#first-task-walkthrough)
- [Where to Get Help](#where-to-get-help)

---

## Prerequisites

| Tool | Version | Check | Install |
|---|---|---|---|
| Python | >= 3.10 | `python --version` | [python.org](https://www.python.org/downloads/) |
| pip | Latest | `pip --version` | `python -m pip install --upgrade pip` |
| Git | Any | `git --version` | [git-scm.com](https://git-scm.com/) |
| Make | Any | `make --version` | Pre-installed on macOS/Linux; Windows: install via [chocolatey](https://chocolatey.org/) (`choco install make`) |
| Docker | Optional | `docker --version` | [docker.com](https://www.docker.com/) (only needed for containerized deployment) |

**Recommended IDE:** VS Code or Cursor with the Python extension.

---

## Environment Setup

### Step 1: Clone the repository

```sh
git clone https://github.com/YOUR_USERNAME/genai-project-template.git
cd genai-project-template
```

### Step 2: Create a virtual environment

```sh
# Create
python -m venv .venv

# Activate
# macOS/Linux:
source .venv/bin/activate
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# Windows (CMD):
.venv\Scripts\activate.bat
```

### Step 3: Install dependencies

```sh
# Core only (LLM clients + API framework)
make install

# Everything (RAG, agents, eval, fine-tuning, observability)
make install-all

# Dev tools (linting, testing, pre-commit hooks)
make dev
```

### Step 4: Configure environment variables

```sh
cp .env.example .env
```

Edit `.env` with your API keys:

```
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
```

Only set the keys for providers you plan to use. The template works with any single provider.

### Step 5: Verify the setup

```sh
# Run the health check
make serve &
curl http://localhost:8000/health
# Should return: {"status": "ok"}

# Run tests
make test
```

### Step 6: Create your first checkpoint

```sh
make checkpoint MSG="Initial setup complete"
```

This creates a local snapshot you can rollback to if anything goes wrong.

---

## Project Tour

Here's a quick orientation of the codebase and what each directory does.

### Where things live

| Directory | Purpose | When you'll touch it |
|---|---|---|
| `config/` | All configuration (YAML) | When changing model params, RAG settings, cache rules, security policies |
| `src/core/` | LLM clients and gateway | When adding a new LLM provider or changing routing |
| `src/api/` | FastAPI endpoints | When adding new API endpoints |
| `src/rag/` | RAG pipeline | When building document Q&A |
| `src/agents/` | Agent workflows | When building multi-agent systems |
| `src/prompts/` | Prompt templates | When creating or modifying prompts |
| `src/cache/` | Caching layer | When optimizing costs |
| `src/guardrails/` | Safety and validation | When adding input/output rules |
| `src/observability/` | Monitoring | When adding metrics or tracing |
| `src/feedback/` | User feedback | When building the data flywheel |
| `src/storage/` | Persistence | When adding a database backend |
| `src/processing/` | Multimodal pipelines | When handling audio, video, or images |
| `src/protocols/` | MCP and A2A | When integrating with external agents or tools |
| `evaluation/` | Eval suites | When adding test cases or quality gates |
| `fine_tuning/` | Training pipeline | When fine-tuning models |
| `tests/` | All tests | When writing tests |
| `scripts/` | Operational scripts | When automating tasks |
| `deploy/` | Deployment configs | When deploying to production |
| `docs/` | Documentation | When documenting architecture or APIs |
| `notebooks/` | Experiments | When prototyping |

### Key files to read first

1. **`config/models.yaml`** -- How LLM providers are configured. This is the single source of truth for which models the app uses.
2. **`src/core/base_llm.py`** -- The interface every LLM provider implements. Understanding this interface is the foundation.
3. **`src/core/model_factory.py`** -- How providers are registered and instantiated. The factory pattern in action.
4. **`src/api/routes.py`** -- The API endpoints. Start here to understand the external interface.
5. **`src/api/schemas.py`** -- Request/response models. What data flows in and out.

### Configuration files

| File | What it controls |
|---|---|
| `config/models.yaml` | LLM providers, models, parameters, default provider |
| `config/rag.yaml` | Chunking strategy, embeddings, retrieval settings, reranker |
| `config/cache.yaml` | Cache tiers, TTL, similarity thresholds |
| `config/routing.yaml` | Routing strategy, fallback chain, circuit breaker settings |
| `config/guardrails.yaml` | Input/output validation rules |
| `config/security.yaml` | OWASP-aligned security policies, rate limits, PII handling |
| `config/protocols.yaml` | MCP and A2A server configuration |
| `config/checkpoint.yaml` | Local checkpoint settings |
| `config/logging.yaml` | Log levels, output formats |
| `config/app.yaml` | API settings, feature flags |
| `config/agents/*.yaml` | Individual agent definitions (one file per agent) |

---

## Development Workflow

### Daily workflow

```
1. Pull latest changes
   git pull origin main

2. Create a checkpoint before starting work
   make checkpoint MSG="Before feature X"

3. Create a feature branch
   git checkout -b feature/my-feature

4. Make changes
   - Edit code in src/
   - Add/update config in config/
   - Write tests in tests/

5. Run quality checks
   make lint          # linter + type checker
   make format        # auto-format code
   make test          # unit tests

6. Commit and push
   git add .
   git commit -m "Add feature X"
   git push origin feature/my-feature

7. Create a pull request
```

### Before committing

Always run:

```sh
make lint       # Check for issues
make format     # Auto-fix formatting
make test       # Run unit tests
```

### Using checkpoints during development

Checkpoints are your safety net for rapid experimentation:

```sh
# Before a risky change
make checkpoint MSG="Before refactoring gateway"

# After experimenting, if it went wrong
make checkpoint-rollback CP=CP-003

# Check what's changed since last checkpoint
make checkpoint-status

# See what a checkpoint contains
python scripts/checkpoint.py diff CP-003
```

---

## How to Add a New Feature

### Adding a new LLM provider

**Files to create:** 1 new file
**Files to modify:** 2 existing files

1. Create `src/core/my_provider_client.py`:

```python
from typing import Any, AsyncIterator
from src.core.base_llm import BaseLLM


class MyProviderClient(BaseLLM):
    def __init__(self, model: str = "default", **kwargs: Any) -> None:
        self.model = model

    async def generate(self, prompt: str, **kwargs: Any) -> str:
        # Call your provider's API here
        ...

    async def stream(self, prompt: str, **kwargs: Any) -> AsyncIterator[str]:
        # Stream tokens from your provider
        ...

    async def chat(self, messages: list[dict], **kwargs: Any) -> dict:
        # Chat completion via your provider
        ...

    def count_tokens(self, text: str) -> int:
        # Use your provider's tokenizer
        ...
```

2. Register in `src/core/model_factory.py`:

```python
from src.core.my_provider_client import MyProviderClient
register_provider("my_provider", MyProviderClient)
```

3. Add config in `config/models.yaml`:

```yaml
providers:
  my_provider:
    model: my-model-name
    temperature: 0.7
    api_key: ${MY_PROVIDER_API_KEY}
```

### Adding a new API endpoint

1. Add the schema to `src/api/schemas.py`:

```python
@dataclass
class SummarizeRequest:
    text: str = ""
    max_length: int = 200

@dataclass
class SummarizeResponse:
    summary: str = ""
    word_count: int = 0
```

2. Add the endpoint to `src/api/routes.py`:

```python
async def summarize(request: dict) -> dict:
    """Summarize input text."""
    # Validate input via guardrails
    # Render prompt via registry
    # Call LLM via core
    # Validate output via guardrails
    # Return response
    ...
```

3. Register the route with FastAPI in your app setup.

### Adding a new agent tool

1. Create the tool in `src/agents/tools/my_tool.py`:

```python
async def my_tool(query: str, **kwargs) -> str:
    """Description of what this tool does."""
    # Tool implementation
    ...
```

2. Register the tool's security policy in `src/guardrails/tool_validator.py`:

```python
validator.register_tool("my_tool", risk_tier=RiskTier.MEDIUM)
```

3. Add the tool to the agent's config in `config/agents/my_agent.yaml`:

```yaml
tools:
  - my_tool
```

### Adding a new evaluation metric

1. Create `evaluation/offline/metrics/my_metric.py`:

```python
def compute_my_metric(predictions: list[str], references: list[str]) -> float:
    """Compute custom metric. Returns a score between 0.0 and 1.0."""
    ...
```

2. Add a threshold in `evaluation/offline/eval_gate.py`:

```python
gate.add_threshold(GateThreshold("my_metric", "gte", 0.80))
```

### Adding a new storage backend

1. Create `src/storage/adapters/my_backend.py`:

```python
from src.storage.base_store import BaseStore

class MyBackendStore(BaseStore):
    async def get(self, key: str) -> dict | None:
        ...

    async def set(self, key: str, value: dict) -> None:
        ...

    async def delete(self, key: str) -> bool:
        ...

    async def exists(self, key: str) -> bool:
        ...
```

---

## Testing Guide

### Test directory structure

```
tests/
  unit/           # Fast, isolated tests (no external dependencies)
  integration/    # Tests with real databases, APIs, or services
  e2e/            # End-to-end tests against the running server
```

### Running tests

```sh
make test              # Unit tests only
make test-integration  # Integration tests
make test-e2e          # End-to-end tests
make test-all          # All tests with coverage report
```

### Writing a unit test

Create `tests/unit/test_my_feature.py`:

```python
import pytest
from src.core.model_factory import register_provider, create_client


class MockLLM:
    async def generate(self, prompt, **kwargs):
        return "mock response"


def test_register_and_create():
    register_provider("mock", MockLLM)
    client = create_client("mock")
    assert client is not None


@pytest.mark.asyncio
async def test_generate():
    register_provider("mock", MockLLM)
    client = create_client("mock")
    result = await client.generate("test prompt")
    assert result == "mock response"
```

### Testing conventions

- Test files: `test_<module>.py`
- Test functions: `test_<behavior>()`
- Use `pytest.mark.asyncio` for async tests
- Mock external APIs (never call real LLM APIs in unit tests)
- Integration tests can use real APIs but should be gated behind environment variables

### Running with coverage

```sh
make test-all
# Opens htmlcov/index.html with coverage report
```

---

## Common Pitfalls

### 1. Forgetting to activate the virtual environment

**Symptom:** `ModuleNotFoundError` when running anything.

**Fix:** Activate your venv before every session:

```sh
source .venv/bin/activate   # macOS/Linux
.venv\Scripts\Activate.ps1  # Windows
```

### 2. Missing API keys

**Symptom:** `AuthenticationError` or `401` from LLM providers.

**Fix:** Check `.env` has the correct API key for your configured provider in `config/models.yaml`.

### 3. Importing across layers incorrectly

**Symptom:** Circular import errors.

**Fix:** Only import from layers at the same level or below. See the [architecture dependency rules](architecture.md#layer-dependency-rules).

### 4. Editing config but seeing no change

**Symptom:** Changed `config/models.yaml` but the app still uses the old model.

**Fix:** If using `make serve` with `--reload`, the server auto-restarts but config is loaded at startup. Restart the server manually if config changes aren't picked up.

### 5. Running `make clean` on Windows

**Symptom:** The `clean` target uses cross-platform Python commands but older Makefile versions may have Unix-specific commands.

**Fix:** Run `make clean` -- the current Makefile uses Python for cross-platform compatibility.

### 6. Docker build fails

**Symptom:** `pip install .` fails inside the Docker container.

**Fix:** Make sure `src/` and `README.md` are present before the install step. The current Dockerfile handles this correctly.

### 7. Checkpoints consuming too much disk

**Symptom:** `.checkpoints/` directory grows large.

**Fix:** Prune old checkpoints:

```sh
python scripts/checkpoint.py prune --keep 10
```

Or adjust `max_checkpoints` in `config/checkpoint.yaml`.

---

## First Task Walkthrough

Here's a concrete task to get you productive: **add a `/summarize` endpoint** that takes text and returns a summary.

### Step 1: Create a checkpoint

```sh
make checkpoint MSG="Before adding summarize endpoint"
```

### Step 2: Add the schema

Edit `src/api/schemas.py` -- add at the bottom:

```python
@dataclass
class SummarizeRequest:
    text: str = ""
    max_length: int = 200
    model: str = "default"

@dataclass
class SummarizeResponse:
    summary: str = ""
    original_length: int = 0
    summary_length: int = 0
```

### Step 3: Create a prompt template

Create `src/prompts/templates/summarize.txt`:

```
Summarize the following text in {{ max_length }} words or fewer.
Be concise and preserve key information.

Text:
{{ text }}

Summary:
```

### Step 4: Add the endpoint

Edit `src/api/routes.py` -- add:

```python
async def summarize(request: dict) -> dict:
    """Summarize input text using the configured LLM."""
    raise NotImplementedError
```

### Step 5: Write a test

Create `tests/unit/test_summarize.py`:

```python
import pytest

def test_summarize_schema():
    from src.api.schemas import SummarizeRequest
    req = SummarizeRequest(text="Hello world", max_length=50)
    assert req.text == "Hello world"
    assert req.max_length == 50
```

### Step 6: Run checks

```sh
make lint
make test
```

### Step 7: Commit

```sh
git add .
git commit -m "Add /summarize endpoint with schema, prompt, and test"
```

You've just added a feature touching 4 files across 3 layers (API, Prompts, Tests) -- and the architecture kept everything organized.

---

## Where to Get Help

| Resource | Location |
|---|---|
| Architecture deep-dive | [`docs/architecture.md`](architecture.md) |
| API endpoint reference | [`docs/api-reference.md`](api-reference.md) |
| Configuration reference | [README.md > Configuration Reference](../README.md#configuration-reference) |
| How-to guides | [README.md > How-To Guides](../README.md#how-to-guides) |
| Design decisions | [`docs/architecture.md` > Design Decisions](architecture.md#design-decisions) |

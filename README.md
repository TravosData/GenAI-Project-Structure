# GenAI Project Template

A universal, production-ready project structure for building **any** Generative AI application. Clone it, configure it, build on it.

Covers chatbots, RAG pipelines, multi-agent systems, voice AI, multimodal processing, MCP/A2A protocols, and everything in between.

---

## Why This Exists

Most GenAI projects start as a single script and become unmanageable fast — prompts hardcoded everywhere, no way to swap models, no evaluation, no cost tracking, no guardrails.

This template solves that from day one:

- **Stress-tested** against 15 real-world production scenarios
- **Benchmarked** against LangChain, LlamaIndex, CrewAI, AutoGen, and Haystack
- **More comprehensive** than any single framework's scaffold — this template ships gateway, caching, guardrails, feedback, evaluation, fine-tuning, voice AI, MCP/A2A protocols, and a local checkpoint system together
- **Zero lock-in** — uses no framework. Swap in LangChain, LlamaIndex, or nothing at all

---

## Quick Start

```sh
# Clone the template
git clone https://github.com/YOUR_USERNAME/genai-project-template.git
cd genai-project-template

# Setup environment
cp .env.example .env
# Edit .env with your API keys (OpenAI, Anthropic, etc.)

# Install dependencies (pick what you need)
make install          # core only
make install-all      # everything including RAG, agents, eval, fine-tuning
make dev              # dev tools (linting, testing, pre-commit hooks)

# Start the API server
make serve            # starts at http://localhost:8000

# Create your first local checkpoint (safety net before making changes)
make checkpoint MSG="Initial state"
```

---

## Project Structure

```
project-root/
|
|-- config/                         # All configuration, zero hardcoding
|   |-- models.yaml                 # Model providers, params, fallback chains
|   |-- rag.yaml                    # Chunk size, overlap, vector DB settings
|   |-- cache.yaml                  # Cache thresholds, TTL, backends
|   |-- routing.yaml                # Cost/latency routing rules, circuit breakers
|   |-- guardrails.yaml             # Safety rules as config
|   |-- logging.yaml                # Log levels, output formats
|   |-- app.yaml                    # API settings, feature flags
|   |-- security.yaml               # OWASP-aligned security policies
|   |-- protocols.yaml              # MCP + A2A protocol configuration
|   |-- checkpoint.yaml             # Local checkpoint/snapshot settings
|   +-- agents/                     # Declarative agent definitions
|       |-- researcher.yaml
|       +-- summarizer.yaml
|
|-- src/                            # Core application code
|   |-- common/                     # Shared utilities
|   |   +-- checkpoint_manager.py   # Local project snapshot engine
|   |
|   |-- core/                       # LLM client abstraction layer
|   |   |-- base_llm.py             # Abstract base for all LLM clients
|   |   |-- openai_client.py        # OpenAI / GPT
|   |   |-- anthropic_client.py     # Claude
|   |   |-- local_client.py         # Ollama / vLLM / local models
|   |   |-- model_factory.py        # Factory to swap providers via config
|   |   +-- gateway/                # Resilience layer
|   |       |-- router.py           # Cost/latency-aware routing
|   |       |-- fallback.py         # Provider fallback chains
|   |       |-- circuit_breaker.py  # Isolate degraded providers
|   |       +-- load_balancer.py    # Distribute across endpoints
|   |
|   |-- prompts/                    # Prompt management (versioned, templated)
|   |   |-- templates/              # Jinja2 / mustache prompt templates
|   |   |-- chains/                 # Multi-step prompt chains
|   |   |-- few_shot_examples/      # Few-shot example sets
|   |   |-- schemas/                # Input/output JSON schemas per prompt
|   |   +-- registry.py             # Prompt loader + version registry
|   |
|   |-- rag/                        # Retrieval-Augmented Generation
|   |   |-- ingestion/              # Document loaders (PDF, text, image, audio)
|   |   |-- chunking/               # Chunking strategies (recursive, semantic)
|   |   |-- embeddings/             # Text + multimodal embedding wrappers
|   |   |-- vector_store/           # Vector DB adapters (Chroma, Pinecone, pgvector)
|   |   |-- retriever/              # Semantic, keyword, hybrid retrieval
|   |   |   |-- reranker.py         # Cross-encoder reranking (coarse to precise)
|   |   |   +-- query_rewriter.py   # Query expansion, decomposition, HyDE
|   |   +-- query_engine.py         # Retrieve, augment, generate
|   |
|   |-- agents/                     # Agent workflows
|   |   |-- base_agent.py           # Base agent class
|   |   |-- orchestrator.py         # Multi-agent coordination
|   |   |-- state_machine.py        # Durable workflow state with checkpointing
|   |   |-- hitl.py                 # Human-in-the-loop approval gates
|   |   |-- checkpointer.py         # Crash recovery + state persistence
|   |   |-- tools/                  # Tool definitions
|   |   |-- memory/                 # Conversation + long-term memory
|   |   +-- planner/                # Task decomposition
|   |
|   |-- protocols/                  # Interoperability protocols
|   |   |-- mcp/                    # Model Context Protocol
|   |   |   |-- server.py           # Expose tools to LLM hosts via JSON-RPC
|   |   |   |-- client.py           # Connect to external MCP servers
|   |   |   +-- tool_registry.py    # Tool schema catalog + validation
|   |   +-- a2a/                    # Agent-to-Agent protocol (Google A2A)
|   |       |-- server.py           # Accept tasks from external agents
|   |       |-- client.py           # Delegate tasks to remote agents
|   |       +-- agent_card.py       # /.well-known/agent.json discovery
|   |
|   |-- cache/                      # Caching layer (30-80% cost reduction)
|   |   |-- exact_cache.py          # Hash-based exact match
|   |   |-- semantic_cache.py       # Embedding similarity-based
|   |   |-- prompt_cache.py         # Provider-level prefix caching
|   |   +-- invalidation.py         # TTL + versioned invalidation
|   |
|   |-- guardrails/                 # Safety + validation (OWASP LLM Top 10)
|   |   |-- input_validators.py     # Sanitization, injection detection
|   |   |-- output_validators.py    # Format checks, toxicity filtering
|   |   |-- content_filter.py       # PII detection, content policy
|   |   +-- tool_validator.py       # Tool allowlists, risk tiers, kill switches
|   |
|   |-- observability/              # Monitoring + cost tracking
|   |   |-- tracer.py               # Distributed tracing (OpenTelemetry)
|   |   |-- token_tracker.py        # Per-request token attribution
|   |   |-- cost_tracker.py         # Cost per user/feature/prompt version
|   |   |-- latency_monitor.py      # P50/P95/P99 tracking
|   |   +-- dashboard.py            # Metrics export (Prometheus, Grafana)
|   |
|   |-- feedback/                   # User feedback + data flywheel
|   |   |-- collector.py            # Thumbs up/down, corrections
|   |   |-- annotation.py           # Flag bad outputs
|   |   |-- dataset_builder.py      # Build training data from production
|   |   +-- quality_scorer.py       # Automated quality scoring
|   |
|   |-- storage/                    # Persistence layer
|   |   |-- base_store.py           # Abstract storage interface
|   |   |-- conversation_store.py   # Chat history
|   |   |-- session_store.py        # User session state
|   |   +-- adapters/               # Postgres, Redis, SQLite adapters
|   |
|   |-- processing/                 # Data processing (multimodal)
|   |   |-- pipeline.py             # Multi-stage workflow orchestrator
|   |   |-- tokenizer.py            # Token counting
|   |   |-- text/                   # Text preprocessing / postprocessing
|   |   |-- image/                  # Image processing pipeline
|   |   |-- audio/                  # Voice AI pipeline
|   |   |   |-- stt.py              # Speech-to-text (batch + streaming)
|   |   |   |-- tts.py              # Text-to-speech (batch + streaming)
|   |   |   |-- vad.py              # Voice activity detection + barge-in
|   |   |   +-- realtime_session.py # Full-duplex STT -> LLM -> TTS
|   |   +-- video/                  # Video processing pipeline
|   |       +-- extractor.py        # Frame extraction, scene detection
|   |
|   +-- api/                        # API serving layer
|       |-- routes.py               # FastAPI endpoints
|       |-- middleware.py            # Auth, rate limiting, logging
|       |-- schemas.py              # Dataclass request/response models
|       +-- streaming.py            # SSE / WebSocket streaming
|
|-- evaluation/                     # Evaluation infrastructure
|   |-- offline/                    # Pre-deployment
|   |   |-- eval_gate.py            # CI/CD gate - blocks deploy on regression
|   |   |-- run_eval.py             # Evaluation runner
|   |   |-- datasets/               # Golden test datasets
|   |   |-- judges/                 # LLM-as-judge definitions
|   |   +-- metrics/                # Custom metric implementations
|   |-- online/                     # Production monitoring (drift, quality, alerts)
|   +-- experiments/                # A/B testing framework
|
|-- fine_tuning/                    # Fine-tuning pipeline
|   |-- data_prep/                  # Training data curation
|   |-- training/                   # LoRA / QLoRA scripts
|   |-- checkpoints/                # Model checkpoints
|   |-- registry/                   # Fine-tuned model registry
|   +-- tracking.py                 # Experiment tracking (MLflow / W&B)
|
|-- .checkpoints/                   # Local snapshots (gitignored)
|-- data/                           # Data storage (gitignored)
|-- docs/                           # Project documentation
|   |-- architecture.md             # 12-layer architecture, data flows, design decisions
|   |-- api-reference.md            # Endpoint reference, schemas, curl examples, streaming
|   +-- onboarding.md               # Developer setup, workflow, first-task walkthrough
|-- notebooks/                      # Experimentation + prototyping
|-- tests/                          # Unit, integration, e2e tests
|-- scripts/                        # Operational scripts
|-- deploy/                         # Dockerfile, docker-compose, k8s, terraform
|
|-- .claude/                         # Claude Code ecosystem
|   |-- settings.json               # Project permissions and config
|   |-- commands/                   # Slash commands (test, review, checkpoint)
|   |-- skills/                     # Reusable AI workflows (code-review, add-feature, refactor)
|   +-- agents/                     # Subagent definitions (reviewer, researcher)
|-- .github/
|   +-- copilot-instructions.md     # GitHub Copilot instructions
|-- .cursor/rules/                   # Cursor IDE rules (.mdc format)
|-- .clinerules/                     # Cline rules
|-- .continue/rules/                 # Continue rules
|-- .amazonq/rules/                  # Amazon Q Developer rules
|-- .aiassistant/rules/              # JetBrains AI rules
|
|-- .env.example                    # Environment variable template
|-- .gitignore                      # Git exclusion rules
|-- .cursorrules                    # Cursor IDE AI rules (legacy format)
|-- .windsurfrules                  # Windsurf/Codeium AI rules
|-- .aider.conf.yml                 # Aider configuration
|-- .mcp.json                       # MCP server config (Claude Code)
|-- CLAUDE.md                       # Claude Code project context
|-- AGENTS.md                       # GitHub Copilot / Cline agent context
|-- pyproject.toml                  # Python project metadata + dependencies
|-- Makefile                        # Developer command shortcuts
|-- LICENSE                         # MIT license
+-- README.md                       # This file
```

---

## Architecture Layers

The application is organized into 12 distinct layers, each independently usable:

```
+-------------------------------------+
|         API / Experience            |  src/api/
+---------+-----------+---------------+
|     Guardrails      | Tool Security |  src/guardrails/
+---------+-----------+---------------+
|  Orchestration / Agents / HITL      |  src/agents/
+---------+-----------+---------------+
|    Protocols (MCP + A2A)            |  src/protocols/
+-------------------------------------+
|     Prompts + Chains + Templates    |  src/prompts/
+-------------------------------------+
|         Caching Layer               |  src/cache/
+-------------------------------------+
|   RAG + Reranking + Query Rewrite   |  src/rag/
+-------------------------------------+
|     LLM Core / Gateway             |  src/core/
+-------------------------------------+
| Processing (Text/Image/Audio/Video) |  src/processing/
+-------------------------------------+
|    Observability + Cost Tracking    |  src/observability/
+-------------------------------------+
|    Feedback + Eval Gates            |  src/feedback/ + evaluation/
+-------------------------------------+
|    Storage + Data + Infra           |  src/storage/ + data/ + deploy/
+-------------------------------------+
```

**Layer descriptions:**

- **API / Experience** -- FastAPI endpoints, request/response schemas, SSE/WebSocket streaming, auth middleware, rate limiting. The entry point for all external interactions.

- **Guardrails & Tool Security** -- Input sanitization, prompt injection detection, output validation, toxicity filtering, PII redaction, tool allowlists with risk tiers, and emergency kill switches. Aligned to the OWASP Top 10 for LLM Applications.

- **Orchestration / Agents / HITL** -- Multi-agent coordination via an orchestrator, durable workflow state machines with checkpointing, human-in-the-loop approval gates for high-risk actions, task decomposition via planners, and conversation/long-term memory.

- **Protocols (MCP + A2A)** -- MCP (Model Context Protocol) for exposing tools, resources, and prompts to LLM hosts via JSON-RPC. A2A (Agent-to-Agent) for inter-agent task delegation across frameworks with Agent Card discovery.

- **Prompts + Chains + Templates** -- Versioned Jinja2/mustache prompt templates, multi-step prompt chains, few-shot example sets, typed I/O schemas per prompt, and a registry for loading and managing prompt versions.

- **Caching Layer** -- Three-tier caching: exact hash match, embedding-based semantic similarity, and provider-level prefix caching. Configurable TTL and versioned invalidation. Can reduce LLM costs by 30-80%.

- **RAG Pipeline** -- Full retrieval-augmented generation: document ingestion (PDF, text, image, audio), configurable chunking strategies (recursive, semantic), text + multimodal embeddings, pluggable vector store adapters (Chroma, Pinecone, pgvector), hybrid retrieval with cross-encoder reranking, query rewriting (expansion, decomposition, HyDE), and end-to-end query engine orchestration.

- **LLM Core / Gateway** -- Provider-agnostic LLM client abstraction with a factory pattern for config-driven provider swapping. The gateway layer adds cost/latency-aware routing, provider fallback chains, circuit breakers to isolate degraded providers, and load balancing across endpoints.

- **Processing (Multimodal)** -- Multi-stage data processing pipelines for text, image, audio, and video. The audio module includes a full voice AI pipeline: STT (streaming), TTS (streaming), VAD with barge-in detection, and a realtime session manager for full-duplex STT -> LLM -> TTS with sub-500ms latency budgets. The video module provides frame extraction and scene detection.

- **Observability + Cost Tracking** -- Distributed tracing via OpenTelemetry, per-request token attribution, cost tracking per user/feature/prompt version, P50/P95/P99 latency monitoring, and metrics export to Prometheus/Grafana dashboards.

- **Feedback + Eval Gates** -- User feedback collection (thumbs up/down, corrections), output annotation for review, automated dataset building from production data, quality scoring. The evaluation module provides offline testing with golden datasets, LLM-as-judge, and a CI/CD eval gate that blocks deployment on quality, cost, or safety regressions. Online monitoring tracks drift and quality in production.

- **Storage + Data + Infra** -- Abstract storage interface with adapters for Postgres, Redis, and SQLite. Conversation history and session state management. Deployment via Docker, docker-compose, Kubernetes manifests, and Terraform scripts.

---

## Configuration Reference

All tunable parameters live in `config/`. No hardcoded values in code. Every config file is optional -- only use the ones your project needs.

### `config/models.yaml` -- LLM Providers

```yaml
default_provider: openai

providers:
  openai:
    model: gpt-4o
    temperature: 0.7
    max_tokens: 4096

  anthropic:
    model: claude-sonnet-4-20250514
    temperature: 0.7

  local:
    model: llama3
    base_url: http://localhost:11434
```

Switch providers by changing `default_provider`. Zero code changes.

### `config/rag.yaml` -- RAG Pipeline

```yaml
chunking:
  strategy: semantic       # recursive | semantic | fixed
  chunk_size: 1024
  overlap: 128

embeddings:
  provider: openai
  model: text-embedding-3-small

retriever:
  strategy: hybrid         # semantic | keyword | hybrid
  top_k: 10
  reranker:
    enabled: true
    model: cross-encoder
    top_k: 5

vector_store:
  provider: chroma         # chroma | pinecone | pgvector
```

### `config/cache.yaml` -- Caching

```yaml
exact_cache:
  enabled: true
  backend: memory          # memory | redis
  ttl: 3600

semantic_cache:
  enabled: true
  similarity_threshold: 0.93
  ttl: 3600

prompt_cache:
  enabled: true
```

### `config/routing.yaml` -- Gateway Routing

```yaml
routing:
  strategy: cost_aware     # round_robin | cost_aware | latency_aware

fallback:
  chain: [openai, anthropic, local]

circuit_breaker:
  failure_threshold: 5
  recovery_timeout: 60
```

### `config/guardrails.yaml` -- Safety Rules

```yaml
input:
  max_tokens: 4096
  injection_detection: true
  pii_scanning: true

output:
  toxicity_threshold: 0.1
  format_validation: true
  max_tokens: 4096
```

### `config/security.yaml` -- OWASP-Aligned Security

```yaml
tool_security:
  require_allowlist: true
  default_risk_tier: medium
  critical_tools_require_approval: true
  global_kill_switch: false

rate_limiting:
  requests_per_minute: 60
  tokens_per_minute: 100000

data_protection:
  redact_pii_in_logs: true
  redact_pii_in_traces: true
  data_retention_days: 90
```

### `config/protocols.yaml` -- MCP + A2A

```yaml
mcp:
  server:
    enabled: false
    transport: stdio        # stdio | sse | streamable-http
    name: genai-app-mcp

a2a:
  server:
    enabled: false
    port: 8001
    agent_name: genai-agent
    capabilities: [streaming, pushNotifications]
```

### `config/checkpoint.yaml` -- Local Checkpoints

```yaml
full_snapshot_interval: 5   # Every 5th checkpoint is a full copy
max_checkpoints: 50         # Auto-prune beyond this count
compression: false          # Compress stored files (slower)
```

### `config/agents/*.yaml` -- Agent Definitions

```yaml
name: researcher
model: gpt-4o
tools:
  - web_search
  - doc_reader
constraints:
  max_tokens_per_turn: 2000
  require_citations: true
  risk_tier: medium
```

---

## How-To Guides

### 1. Build a Simple Chatbot

**Modules needed:** `src/core/`, `src/prompts/`, `src/storage/`, `src/api/`

**Steps:**

1. Configure your LLM provider in `config/models.yaml`
2. Create a system prompt template in `src/prompts/templates/`
3. Implement the chat endpoint in `src/api/routes.py`
4. Conversation history is persisted via `src/storage/conversation_store.py`
5. Start the server: `make serve`

```
config/models.yaml           -- choose provider and model
src/core/model_factory.py    -- creates the LLM client from config
src/prompts/templates/       -- your system prompt goes here
src/prompts/registry.py      -- loads and renders prompt templates
src/storage/conversation_store.py -- persists chat history
src/api/routes.py            -- FastAPI chat endpoint
src/api/streaming.py         -- SSE token streaming
src/api/middleware.py         -- auth + rate limiting
```

### 2. Build a RAG Q&A System

**Modules needed:** `src/rag/`, `src/core/`, `src/processing/`, `config/rag.yaml`

**Steps:**

1. Configure chunking, embeddings, and retrieval in `config/rag.yaml`
2. Implement document loaders in `src/rag/ingestion/` for your file types
3. Choose a chunking strategy in `src/rag/chunking/`
4. Configure your embedding model in `src/rag/embeddings/`
5. Set up your vector store in `src/rag/vector_store/`
6. Enable reranking for better accuracy in `src/rag/retriever/reranker.py`
7. Enable query rewriting for better recall in `src/rag/retriever/query_rewriter.py`
8. Run ingestion: `make ingest`
9. The query engine in `src/rag/query_engine.py` orchestrates: retrieve -> rerank -> augment -> generate

```
config/rag.yaml                      -- all RAG parameters
src/rag/ingestion/                   -- load PDFs, docs, images, audio
src/rag/chunking/                    -- split into chunks (recursive/semantic)
src/rag/embeddings/                  -- generate vector embeddings
src/rag/vector_store/                -- store in Chroma/Pinecone/pgvector
src/rag/retriever/                   -- hybrid search (semantic + keyword)
src/rag/retriever/reranker.py        -- cross-encoder reranking
src/rag/retriever/query_rewriter.py  -- query expansion, HyDE, decomposition
src/rag/query_engine.py              -- end-to-end pipeline orchestration
```

### 3. Build a Multi-Agent System

**Modules needed:** `src/agents/`, `src/guardrails/`, `config/agents/`

**Steps:**

1. Define each agent's identity, tools, and constraints in `config/agents/*.yaml`
2. Implement tools agents can call in `src/agents/tools/`
3. Register tool security policies in `src/guardrails/tool_validator.py`
4. Use the orchestrator to coordinate agents: `src/agents/orchestrator.py`
5. For complex workflows, use the state machine: `src/agents/state_machine.py`
6. For high-risk actions, enable HITL approval gates: `src/agents/hitl.py`

```
config/agents/                       -- declarative agent definitions (YAML)
src/agents/base_agent.py             -- abstract agent interface
src/agents/orchestrator.py           -- multi-agent coordination
src/agents/state_machine.py          -- durable workflow with checkpointing
src/agents/hitl.py                   -- human approval gates + kill switch
src/agents/checkpointer.py           -- crash recovery + state persistence
src/agents/tools/                    -- tool implementations
src/agents/memory/                   -- conversation + long-term memory
src/agents/planner/                  -- task decomposition
src/guardrails/tool_validator.py     -- tool allowlists, risk tiers
```

### 4. Build a Voice AI Application

**Modules needed:** `src/processing/audio/`, `src/core/`, `config/models.yaml`

**Steps:**

1. Configure STT and TTS providers in `config/models.yaml`
2. Implement your STT provider in `src/processing/audio/stt.py`
3. Implement your TTS provider in `src/processing/audio/tts.py`
4. The VAD module handles voice activity detection and barge-in: `src/processing/audio/vad.py`
5. The realtime session orchestrates the full pipeline: `src/processing/audio/realtime_session.py`
6. Target latency: VAD (50ms) + STT (200ms) + LLM first token (150ms) + TTS first chunk (100ms) = 500ms total

```
src/processing/audio/stt.py              -- speech-to-text (batch + streaming)
src/processing/audio/tts.py              -- text-to-speech (streaming overlap)
src/processing/audio/vad.py              -- voice activity detection + barge-in
src/processing/audio/realtime_session.py -- full-duplex STT -> LLM -> TTS
```

### 5. Expose Tools via MCP (Model Context Protocol)

**Modules needed:** `src/protocols/mcp/`, `config/protocols.yaml`

**Steps:**

1. Enable the MCP server in `config/protocols.yaml`
2. Register your tools with JSON schemas in `src/protocols/mcp/tool_registry.py`
3. Expose tools, resources, and prompts via `src/protocols/mcp/server.py`
4. Connect to external MCP servers using `src/protocols/mcp/client.py`

MCP standardizes tool exposure to any LLM host (IDEs, agents, apps) using JSON-RPC. Transport options: stdio, SSE, or streamable-http.

```
config/protocols.yaml                -- enable and configure MCP server
src/protocols/mcp/server.py          -- expose tools/resources/prompts
src/protocols/mcp/client.py          -- connect to external MCP servers
src/protocols/mcp/tool_registry.py   -- register tools with JSON schemas
```

### 6. Connect Agents via A2A (Agent-to-Agent Protocol)

**Modules needed:** `src/protocols/a2a/`, `config/protocols.yaml`

**Steps:**

1. Enable the A2A server in `config/protocols.yaml`
2. Define your agent's capabilities in `src/protocols/a2a/agent_card.py`
3. Accept tasks from external agents via `src/protocols/a2a/server.py`
4. Delegate tasks to remote agents via `src/protocols/a2a/client.py`

A2A enables agent-to-agent interoperability across different frameworks and vendors. Agents discover each other via Agent Cards at `/.well-known/agent.json`.

```
config/protocols.yaml                -- configure A2A server and peers
src/protocols/a2a/server.py          -- accept tasks from external agents
src/protocols/a2a/client.py          -- delegate tasks to remote agents
src/protocols/a2a/agent_card.py      -- advertise capabilities
```

### 7. Use Project Checkpoints (Local Snapshots)

Checkpoints are **local, git-independent snapshots** of your project. They let you save your current state, experiment freely, and rollback instantly if something breaks. Think of them as quick save/load points that live entirely on your machine -- never pushed to git.

**When to use checkpoints (instead of git):**

- Before risky refactors or experimental changes
- During rapid prototyping when you don't want messy commit history
- As a safety net before running destructive scripts
- When switching between experiments you haven't committed yet

**Create a checkpoint:**

```sh
# With a descriptive message
python scripts/checkpoint.py create "Before refactoring RAG pipeline"

# Or use Makefile shortcut
make checkpoint MSG="Before refactoring RAG pipeline"

# Without a message (auto-generates from change summary)
python scripts/checkpoint.py create
```

**List all checkpoints:**

```sh
python scripts/checkpoint.py list

# Output:
#   ID         Type         Timestamp              Changes              Message
#   ---------- ------------ ---------------------- -------------------- --------
#   CP-001     full         2026-03-22 21:30:00    +120 ~0 -0           Initial checkpoint
#   CP-002     incremental  2026-03-22 22:15:00    +2 ~3 -0             Added reranker
#   CP-003     incremental  2026-03-23 10:00:00    +0 ~5 -1             Refactored gateway

# Show file-level details
python scripts/checkpoint.py list --verbose
```

**Inspect what changed in a checkpoint:**

```sh
python scripts/checkpoint.py diff CP-003

# Output:
#   Modified (5):
#     ~ src/core/gateway/router.py
#     ~ src/core/gateway/fallback.py
#     ~ config/routing.yaml
#   Deleted (1):
#     - src/core/gateway/old_router.py
```

**Rollback to a previous checkpoint:**

```sh
# Rollback to CP-002 (a safety checkpoint of current state is auto-created first)
python scripts/checkpoint.py rollback CP-002

# Or use Makefile shortcut
make checkpoint-rollback CP=CP-002

# Skip the safety checkpoint (not recommended)
python scripts/checkpoint.py rollback CP-002 --no-safety
```

**Check current status and pending changes:**

```sh
python scripts/checkpoint.py status

# Output:
#   Latest checkpoint: CP-003 (incremental)
#   Total checkpoints: 3
#   Pending changes:   4 files changed since last checkpoint
#     +1 added, ~3 modified
```

**Prune old checkpoints:**

```sh
# Keep only the last 10 checkpoints, remove the rest
python scripts/checkpoint.py prune --keep 10
```

**How it works under the hood:**

- Checkpoints are stored in `.checkpoints/` (gitignored -- never committed)
- Every 5th checkpoint is a **full snapshot**; others are **incremental** (only changed files are stored)
- Each checkpoint records a **manifest** (all files + SHA-256 hashes) and a **changeset** (added/modified/deleted)
- Rollback reconstructs state by layering changes from the nearest full snapshot forward
- A **safety checkpoint** is auto-created before any rollback to prevent accidental data loss
- Zero external dependencies -- uses only Python standard library (`hashlib`, `shutil`, `json`, `pathlib`)
- Configure full snapshot interval, max checkpoints, and exclude patterns in `config/checkpoint.yaml`

### 8. Run Evaluation with CI/CD Gates

**Modules needed:** `evaluation/`, `src/feedback/`

**Steps:**

1. Add golden test cases to `evaluation/offline/datasets/`
2. Define custom metrics in `evaluation/offline/metrics/`
3. Optionally define LLM judges in `evaluation/offline/judges/`
4. Configure quality thresholds in `evaluation/offline/eval_gate.py`
5. Run evaluation: `make eval`
6. The eval gate blocks deployment if quality, cost, or safety thresholds fail

```
evaluation/offline/datasets/     -- golden test cases (JSONL)
evaluation/offline/metrics/      -- custom metric implementations
evaluation/offline/judges/       -- LLM-as-judge definitions
evaluation/offline/run_eval.py   -- evaluation runner
evaluation/offline/eval_gate.py  -- CI/CD quality gate
evaluation/online/               -- production drift and quality monitoring
evaluation/experiments/          -- A/B testing framework
```

### 9. Fine-Tune a Model

**Modules needed:** `fine_tuning/`, `src/feedback/`

**Steps:**

1. Curate training data in `fine_tuning/data_prep/` or build it from production feedback using `src/feedback/dataset_builder.py`
2. Write training scripts (LoRA/QLoRA) in `fine_tuning/training/`
3. Track experiments with `fine_tuning/tracking.py` (integrates with MLflow or W&B)
4. Model checkpoints are saved to `fine_tuning/checkpoints/`
5. Register and promote models via `fine_tuning/registry/`

```
fine_tuning/data_prep/       -- training data curation
fine_tuning/training/        -- LoRA / QLoRA training scripts
fine_tuning/checkpoints/     -- model checkpoint storage
fine_tuning/registry/        -- fine-tuned model registry
fine_tuning/tracking.py      -- experiment tracking (MLflow / W&B)
src/feedback/dataset_builder.py -- build training data from production
```

### 10. Add a New LLM Provider

1. Create `src/core/new_provider_client.py` implementing the `BaseLLM` interface from `base_llm.py`
2. Register it in `src/core/model_factory.py`
3. Add the provider's config block in `config/models.yaml`
4. Optionally add it to the fallback chain in `config/routing.yaml`

That's it -- 2 new files, 2 modified. Fully isolated, zero impact on existing code.

---

## Commands

| Command | Description |
|---|---|
| `make install` | Install core dependencies |
| `make install-all` | Install all optional dependencies (RAG, agents, eval, etc.) |
| `make dev` | Install dev tools + pre-commit hooks |
| `make serve` | Start API server at `localhost:8000` |
| `make ingest` | Run data ingestion pipeline |
| `make eval` | Run offline evaluation |
| `make eval-gate` | Run evaluation with deployment quality gate |
| `make test` | Run unit tests |
| `make test-all` | Run all tests with coverage report |
| `make lint` | Run linter + type checker |
| `make format` | Auto-format code |
| `make docker-build` | Build Docker image |
| `make docker-up` | Start with Docker Compose |
| `make docker-down` | Stop Docker Compose |
| `make clean` | Remove caches and build artifacts |
| `make mcp-serve` | Start MCP server |
| `make checkpoint MSG="message"` | Create a local checkpoint with message |
| `make checkpoint-list` | List all checkpoints |
| `make checkpoint-rollback CP=CP-003` | Rollback to a specific checkpoint |
| `make checkpoint-status` | Show checkpoint status + pending changes |

---

## Design Principles

| Principle | How It's Implemented |
|---|---|
| **Provider abstraction** | `base_llm.py` defines the interface; `model_factory.py` creates clients from config. Swap providers by editing `config/models.yaml` -- zero code changes. |
| **Prompt-as-code** | Versioned Jinja2 templates in `src/prompts/templates/` with typed I/O schemas in `src/prompts/schemas/`. Loaded via `registry.py`. |
| **Config over code** | 12 YAML config files in `config/` covering models, RAG, caching, routing, guardrails, security, protocols, agents, logging, app settings, and checkpoints. |
| **Evaluation as infrastructure** | Three-tier eval: offline golden datasets + online production monitoring + A/B experiments. CI/CD eval gate blocks deployment on quality/cost regression. |
| **OWASP-aligned security** | Input sanitization, injection detection, output validation, PII redaction, tool allowlists with risk tiers, rate limiting, kill switches, and secrets management. |
| **Cost-aware** | Per-request token tracking, cost attribution per user/feature/prompt, semantic caching (30-80% cost reduction), and cost-aware routing across providers. |
| **Resilient** | Provider fallback chains, circuit breakers to isolate degraded providers, load balancing across endpoints, retry logic, and graceful degradation. |
| **Feedback-driven** | Capture user corrections -> annotate bad outputs -> build training datasets -> fine-tune -> evaluate -> deploy. The complete data flywheel. |
| **Multimodal-ready** | Separate processing pipelines for text, image, audio, and video. Multimodal embeddings in the RAG pipeline. |
| **Voice AI-ready** | Full voice pipeline: STT (streaming), TTS (streaming overlap), VAD with barge-in detection, and realtime session manager with sub-500ms latency budgets. |
| **Protocol-native** | MCP for exposing tools/resources to any LLM host. A2A for agent-to-agent interoperability across frameworks. Both configurable via `config/protocols.yaml`. |
| **Enterprise-grade agents** | Durable state machines with checkpointing, human-in-the-loop approval gates, tool risk tiers, emergency kill switches, and workflow governance. |
| **Local checkpoints** | Git-independent snapshots with incremental backups, change tracking, and instant rollback. Stored in `.checkpoints/` -- never committed. |
| **Use only what you need** | Every module is optional. Building a simple chatbot? Use `src/core/` and `src/api/`. Need RAG? Add `src/rag/`. Need agents? Add `src/agents/`. |

---

## Scenario Validation

This structure was stress-tested against 15 production scenarios and benchmarked against LangChain, LlamaIndex, CrewAI, AutoGen, and Haystack:

| # | Scenario | Result | What Was Tested |
|---|---|---|---|
| 1 | Simple Chatbot | PASS | 8 files touched, minimal setup, streaming works |
| 2 | RAG Document Q&A | PASS | Full pipeline with reranking + query rewriting, independently testable stages |
| 3 | Multi-Agent Workflow | PASS | State machine, HITL, checkpointing, orchestrator coordination |
| 4 | Provider Outage | PASS | Config-only failover via fallback chain, zero code changes |
| 5 | Token Cost Spike | PASS | Full observability -> cost diagnosis -> config fix (routing/caching) |
| 6 | New LLM Provider | PASS | 2 new files, 2 modified, fully isolated from existing code |
| 7 | Multimodal Processing | PASS | Text, image, audio, video pipelines with unified orchestration |
| 8 | Voice AI (STT/LLM/TTS) | PASS | Streaming overlap, VAD, barge-in handling, latency budgets |
| 9 | Enterprise Workflow | PASS | State machine + HITL + tool risk tiers + kill switches |
| 10 | MCP Tool Exposure | PASS | Server, client, tool registry with strict JSON schemas |
| 11 | A2A Agent Federation | PASS | Server, client, agent card discovery at /.well-known/agent.json |
| 12 | Document Processing | PASS | Ingestion + classification via processing pipeline |
| 13 | CI/CD Quality Gate | PASS | Eval gate blocks deploy on quality/cost/safety regression |
| 14 | Fine-tune with Tracking | PASS | Experiment tracking, artifact registry, model promotion |
| 15 | Prompt Regression | PASS | Online detection -> offline diagnosis -> fix -> verify -> deploy |

---

## AI Coding Agent Support

This template works out-of-the-box with **9 AI coding agents**. Each agent gets project context, architecture rules, conventions, and commands in its native format -- so it understands the codebase immediately after cloning.

| Agent | Config File(s) | Format |
|---|---|---|
| **Claude Code** | [`CLAUDE.md`](CLAUDE.md), [`.claude/`](.claude/) (settings, commands, skills, agents), [`.mcp.json`](.mcp.json) | Markdown + JSON. Full ecosystem: slash commands (`/test`, `/review`, `/checkpoint`), reusable skills (code-review, add-feature, refactor), subagents (reviewer, researcher), project permissions. |
| **GitHub Copilot** | [`AGENTS.md`](AGENTS.md), [`.github/copilot-instructions.md`](.github/copilot-instructions.md) | Markdown. Repo-wide instructions + agent context. `AGENTS.md` also read by Cline. |
| **Cursor** | [`.cursorrules`](.cursorrules), [`.cursor/rules/`](.cursor/rules/) | Legacy `.cursorrules` + modern `.mdc` rules with YAML frontmatter (`globs`, `alwaysApply`). Three rule files: architecture, conventions, patterns. |
| **Windsurf** | [`.windsurfrules`](.windsurfrules) | Plain text. Also read by Cline for cross-tool compatibility. |
| **Cline** | [`.clinerules/`](.clinerules/) | Markdown with `paths:` frontmatter. Auto-reads `.cursorrules`, `.windsurfrules`, and `AGENTS.md`. |
| **Continue** | [`.continue/rules/`](.continue/rules/) | Markdown with YAML frontmatter (`name`, `globs`, `alwaysApply`). |
| **Amazon Q** | [`.amazonq/rules/`](.amazonq/rules/) | Markdown. Project-level rules. |
| **JetBrains AI** | [`.aiassistant/rules/`](.aiassistant/rules/) | Markdown. Supports file pattern activation in IDE settings. |
| **Aider** | [`.aider.conf.yml`](.aider.conf.yml) | YAML. Auto-reads `CLAUDE.md` and docs via `read:` directive. Auto-lint and auto-test enabled. |

All agents receive the same core knowledge in their native format:

- The 12-layer architecture and dependency rules
- How to add new LLM providers, endpoints, tools, and storage backends
- Which config files control which behavior
- How to run tests, lint, format, evaluate, and deploy
- What files to never modify (`.gitkeep`, checkpoint internals, `.gitignore` rules)

**Claude Code bonus:** The `.claude/` ecosystem includes slash commands, reusable skills with auto-activation, and subagents for delegated code review and codebase exploration.

---

## Documentation

| Document | Description |
|---|---|
| [Architecture Guide](docs/architecture.md) | 12-layer architecture, data flow diagrams, dependency rules, request lifecycle, design decisions |
| [API Reference](docs/api-reference.md) | Endpoint reference, request/response schemas, auth, error codes, curl examples, SSE/WebSocket streaming |
| [Onboarding Guide](docs/onboarding.md) | Environment setup, project tour, development workflow, how to add features, testing guide, first-task walkthrough |

---

## Contributing

1. Fork the repo
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Make your changes
4. Create a checkpoint before testing: `python scripts/checkpoint.py create "Pre-test"`
5. Run tests: `make test-all`
6. Run linting: `make lint`
7. Submit a pull request

---

## License

MIT -- see [LICENSE](LICENSE).

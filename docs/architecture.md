# Architecture Guide

This document describes the internal architecture of the GenAI Project Template -- the layer model, component interactions, request lifecycle, data flows, dependency rules, and the reasoning behind key design decisions.

Read this when you need to understand *why* things are structured the way they are, not just *what* exists.

---

## Table of Contents

- [System Overview](#system-overview)
- [Layer Model](#layer-model)
- [Layer Dependency Rules](#layer-dependency-rules)
- [Request Lifecycle](#request-lifecycle)
- [RAG Data Flow](#rag-data-flow)
- [Agent Execution Flow](#agent-execution-flow)
- [Voice AI Pipeline](#voice-ai-pipeline)
- [Gateway and Resilience](#gateway-and-resilience)
- [Caching Strategy](#caching-strategy)
- [Observability Pipeline](#observability-pipeline)
- [Feedback and Data Flywheel](#feedback-and-data-flywheel)
- [Protocol Interoperability](#protocol-interoperability)
- [Security Model](#security-model)
- [Extension Points](#extension-points)
- [Design Decisions](#design-decisions)

---

## System Overview

The template is organized as a **layered monolith** -- a single deployable unit with strict internal boundaries between 12 layers. Each layer is independently usable: a simple chatbot touches 3 layers, a full production RAG system touches 8-10.

```
Request Flow (top to bottom):

  Client (HTTP / WebSocket / MCP / A2A)
       |
       v
  +-----------+     +--------------+
  |  API      | <-> |  Guardrails  |   Input validation, injection detection
  +-----------+     +--------------+
       |
       v
  +-----------+     +--------------+
  |  Agents   | <-> |  Protocols   |   Orchestration, MCP/A2A interop
  +-----------+     +--------------+
       |
       v
  +-----------+     +--------------+
  |  Prompts  | <-> |  Cache       |   Template rendering, cache lookup
  +-----------+     +--------------+
       |
       v
  +-----------+
  |  RAG      |    Retrieve, rerank, augment
  +-----------+
       |
       v
  +-----------+
  |  Core     |    LLM call via gateway (routing, fallback, circuit breaker)
  +-----------+
       |
       v
  +-----------+     +--------------+     +------------+
  |  Observe  | <-> |  Feedback    | <-> |  Storage   |
  +-----------+     +--------------+     +------------+
```

### Key properties

- **No circular dependencies** -- data flows top-to-bottom; lower layers never import upper layers.
- **Config-driven** -- every tunable parameter lives in `config/*.yaml`, never hardcoded.
- **Provider-agnostic** -- the `BaseLLM` abstraction means swapping OpenAI for Anthropic or a local model requires zero code changes (only `config/models.yaml`).

---

## Layer Model

### Layer 1: API / Experience (`src/api/`)

The entry point for all external interactions. Handles HTTP request/response, authentication, rate limiting, and streaming.

| Component | File | Responsibility |
|---|---|---|
| Routes | `routes.py` | FastAPI endpoint definitions (`/health`, `/chat`, `/query`, `/feedback`) |
| Middleware | `middleware.py` | `AuthMiddleware`, `RateLimiter`, `RequestLogger` |
| Schemas | `schemas.py` | Pydantic/dataclass request/response models |
| Streaming | `streaming.py` | `SSEStream` (Server-Sent Events), `WebSocketHandler` |

**Design choice:** Routes are async functions (standard FastAPI convention), not classes. Middleware classes wrap framework-agnostic logic so they can be reused if you swap FastAPI for another framework.

### Layer 2: Guardrails (`src/guardrails/`)

All safety and validation logic, aligned to the OWASP Top 10 for LLM Applications.

| Component | File | Responsibility |
|---|---|---|
| Input validation | `input_validators.py` | Sanitization, injection detection, PII scanning |
| Output validation | `output_validators.py` | Format checks, toxicity filtering, hallucination flagging |
| Content filter | `content_filter.py` | PII detection, content policy enforcement |
| Tool security | `tool_validator.py` | Tool allowlists, `RiskTier` enum, kill switches |

**Design choice:** Guardrails are a separate layer (not embedded in routes or agents) so they can be applied consistently regardless of entry point -- API, MCP, A2A, or internal agent calls.

### Layer 3: Agents (`src/agents/`)

Multi-agent orchestration with durable state, human oversight, and crash recovery.

| Component | File | Responsibility |
|---|---|---|
| Base agent | `base_agent.py` | Abstract `BaseAgent` with `run()` and `plan()` |
| Orchestrator | `orchestrator.py` | Multi-agent coordination, task delegation |
| State machine | `state_machine.py` | `WorkflowState` enum, durable transitions, checkpointing |
| HITL | `hitl.py` | `HITLManager` for human approval gates |
| Checkpointer | `checkpointer.py` | Crash recovery, state persistence |
| Tools | `tools/` | Tool implementations agents can invoke |
| Memory | `memory/` | Conversation and long-term memory |
| Planner | `planner/` | Task decomposition strategies |

**Design choice:** State machines are explicit (not hidden in framework internals) so you can inspect, debug, and resume workflows after crashes. HITL is a first-class citizen, not an afterthought.

### Layer 4: Protocols (`src/protocols/`)

Interoperability with external systems via standardized protocols.

| Sublayer | Directory | Responsibility |
|---|---|---|
| MCP | `mcp/` | Model Context Protocol -- expose tools/resources/prompts to LLM hosts via JSON-RPC |
| A2A | `a2a/` | Agent-to-Agent protocol -- inter-agent task delegation across frameworks |

**MCP components:** `server.py` (expose tools), `client.py` (consume external tools), `tool_registry.py` (schema catalog).

**A2A components:** `server.py` (accept tasks), `client.py` (delegate tasks), `agent_card.py` (`/.well-known/agent.json` discovery).

### Layer 5: Prompts (`src/prompts/`)

Versioned prompt management with typed schemas.

| Component | Path | Responsibility |
|---|---|---|
| Templates | `templates/` | Jinja2/mustache prompt templates |
| Chains | `chains/` | Multi-step prompt chains |
| Few-shot | `few_shot_examples/` | Example sets for in-context learning |
| Schemas | `schemas/` | JSON schemas for prompt I/O |
| Registry | `registry.py` | `PromptRegistry` -- load, render, version prompts |

### Layer 6: Cache (`src/cache/`)

Three-tier caching to reduce LLM costs by 30-80%.

| Component | File | Responsibility |
|---|---|---|
| Exact cache | `exact_cache.py` | Hash-based exact match (fastest, cheapest) |
| Semantic cache | `semantic_cache.py` | Embedding similarity (catches paraphrases) |
| Prompt cache | `prompt_cache.py` | Provider-level prefix caching |
| Invalidation | `invalidation.py` | TTL and versioned invalidation |

**Lookup order:** Exact -> Semantic -> Prompt -> LLM call. Each tier is independently toggleable via `config/cache.yaml`.

### Layer 7: RAG (`src/rag/`)

Full retrieval-augmented generation pipeline.

| Component | Path | Responsibility |
|---|---|---|
| Ingestion | `ingestion/` | Document loaders (PDF, text, image, audio) |
| Chunking | `chunking/` | Recursive, semantic, fixed-size strategies |
| Embeddings | `embeddings/` | Text + multimodal embedding wrappers |
| Vector store | `vector_store/` | Adapters (Chroma, Pinecone, pgvector) |
| Retriever | `retriever/` | Hybrid search (semantic + keyword) |
| Reranker | `retriever/reranker.py` | Cross-encoder reranking |
| Query rewriter | `retriever/query_rewriter.py` | Query expansion, decomposition, HyDE |
| Query engine | `query_engine.py` | End-to-end orchestration: retrieve -> rerank -> augment -> generate |

### Layer 8: Core / Gateway (`src/core/`)

Provider-agnostic LLM abstraction with a resilience layer.

| Component | File | Responsibility |
|---|---|---|
| Base LLM | `base_llm.py` | Abstract interface: `generate`, `stream`, `chat`, `count_tokens` |
| OpenAI client | `openai_client.py` | OpenAI/GPT implementation |
| Anthropic client | `anthropic_client.py` | Claude implementation |
| Local client | `local_client.py` | Ollama/vLLM/local models |
| Factory | `model_factory.py` | `register_provider`, `create_client`, `get_default_client` |
| Router | `gateway/router.py` | Cost/latency-aware request routing |
| Fallback | `gateway/fallback.py` | `FallbackChain` (alias: `FallbackManager`) |
| Circuit breaker | `gateway/circuit_breaker.py` | Isolate degraded providers |
| Load balancer | `gateway/load_balancer.py` | Distribute across endpoints |

### Layer 9: Processing (`src/processing/`)

Multimodal data processing pipelines.

| Component | Path | Responsibility |
|---|---|---|
| Pipeline | `pipeline.py` | Multi-stage workflow orchestrator |
| Tokenizer | `tokenizer.py` | Token counting utilities |
| Text | `text/` | Text preprocessing/postprocessing |
| Image | `image/` | Image processing pipeline |
| Audio | `audio/` | Voice AI: STT, TTS, VAD, realtime sessions |
| Video | `video/` | Frame extraction, scene detection |

### Layer 10: Observability (`src/observability/`)

Monitoring, cost tracking, and operational visibility.

| Component | File | Responsibility |
|---|---|---|
| Tracer | `tracer.py` | Distributed tracing (OpenTelemetry) |
| Token tracker | `token_tracker.py` | Per-request token attribution |
| Cost tracker | `cost_tracker.py` | Cost per user/feature/prompt version |
| Latency monitor | `latency_monitor.py` | P50/P95/P99 tracking |
| Dashboard | `dashboard.py` | Metrics export (Prometheus, Grafana) |

### Layer 11: Feedback (`src/feedback/`)

User feedback collection and the data flywheel.

| Component | File | Responsibility |
|---|---|---|
| Collector | `collector.py` | Thumbs up/down, corrections |
| Annotation | `annotation.py` | Flag bad outputs for review |
| Dataset builder | `dataset_builder.py` | Build training data from production |
| Quality scorer | `quality_scorer.py` | Automated quality scoring |

### Layer 12: Storage (`src/storage/`)

Persistence layer with pluggable backends.

| Component | File | Responsibility |
|---|---|---|
| Base store | `base_store.py` | Abstract storage interface |
| Conversation | `conversation_store.py` | Chat history persistence |
| Session | `session_store.py` | User session state |
| Adapters | `adapters/` | Postgres, Redis, SQLite implementations |

---

## Layer Dependency Rules

Layers may only depend on layers **at the same level or below**. This prevents circular imports and keeps the architecture testable.

```
Layer                   May depend on
-----                   -------------
API (1)                 Guardrails, Agents, Prompts, Cache, RAG, Core, Observe, Storage
Guardrails (2)          Core (for token counting), Config
Agents (3)              Core, Prompts, Tools, Memory, Storage, Guardrails, Protocols
Protocols (4)           Core, Agents, Guardrails
Prompts (5)             Config only (no runtime deps)
Cache (6)               Core (for embeddings in semantic cache), Storage
RAG (7)                 Core, Processing, Storage
Core (8)                Config only (provider SDKs are external)
Processing (9)          Config only (processing SDKs are external)
Observability (10)      Config only (exports to external systems)
Feedback (11)           Storage
Storage (12)            Config only (DB drivers are external)
```

**Rule:** If you find yourself importing from a higher layer, you have a design problem. Use dependency injection or events instead.

---

## Request Lifecycle

A complete chat request flows through the system like this:

```
1. Client sends POST /chat
       |
2. API layer receives request
   ├── AuthMiddleware.authenticate()
   ├── RateLimiter.check()
   └── RequestLogger.log_request()
       |
3. Guardrails (input)
   ├── InputValidator.validate() -- injection detection, PII scan
   └── If blocked -> return 422 with reason
       |
4. Cache lookup
   ├── ExactCache.get() -- hash match
   ├── SemanticCache.get() -- embedding similarity
   └── If hit -> skip to step 8
       |
5. Prompt rendering
   └── PromptRegistry.render() -- load template, inject variables
       |
6. Core / Gateway
   ├── Router.route() -- select provider by cost/latency
   ├── FallbackChain.execute() -- try providers in sequence
   ├── CircuitBreaker.call() -- skip degraded providers
   └── BaseLLM.generate() or .stream()
       |
7. Guardrails (output)
   ├── OutputValidator.validate() -- format, toxicity
   └── ContentFilter.filter() -- PII redaction
       |
8. Cache store
   ├── ExactCache.set()
   └── SemanticCache.set()
       |
9. Observability
   ├── Tracer.end_span()
   ├── TokenTracker.record()
   ├── CostTracker.record()
   └── LatencyMonitor.record()
       |
10. Response
    ├── Streaming: SSEStream or WebSocketHandler
    └── Non-streaming: JSON response
```

---

## RAG Data Flow

### Ingestion (offline)

```
Raw documents (PDF, text, image, audio)
       |
1. Ingestion -> src/rag/ingestion/
   └── Document loaders extract text + metadata
       |
2. Processing -> src/processing/
   └── Preprocessing (cleaning, normalization)
       |
3. Chunking -> src/rag/chunking/
   ├── Recursive text splitter (default)
   ├── Semantic chunker (sentence-boundary aware)
   └── Fixed-size chunker (simple)
       |
4. Embedding -> src/rag/embeddings/
   └── Generate vector embeddings per chunk
       |
5. Storage -> src/rag/vector_store/
   └── Upsert to vector DB (Chroma / Pinecone / pgvector)
```

### Query (online)

```
User question
       |
1. Query rewrite -> src/rag/retriever/query_rewriter.py
   ├── Query expansion (add synonyms/related terms)
   ├── Query decomposition (split complex questions)
   └── HyDE (generate hypothetical answer, embed that)
       |
2. Retrieval -> src/rag/retriever/
   ├── Semantic search (embedding similarity)
   ├── Keyword search (BM25)
   └── Hybrid (combine both with weighted scores)
       |
3. Reranking -> src/rag/retriever/reranker.py
   └── Cross-encoder reranking (coarse-to-precise refinement)
       |
4. Augmentation -> src/rag/query_engine.py
   └── Build prompt: system template + retrieved contexts + user question
       |
5. Generation -> src/core/
   └── LLM generates answer grounded in retrieved context
```

---

## Agent Execution Flow

```
Task received (from API, MCP, or A2A)
       |
1. Orchestrator.run_workflow()
   └── Decomposes task into steps, assigns to agents
       |
2. For each step:
   ├── StateMachine.transition(new_state)
   ├── StateMachine.checkpoint() -- persist state for crash recovery
   ├── BaseAgent.plan() -- determine required tools
   ├── ToolValidator.validate() -- check tool allowlist + risk tier
   │   └── If risk_tier == "critical" -> HITLManager.request_approval()
   ├── BaseAgent.run() -- execute with tools
   └── Checkpointer.save() -- persist results
       |
3. On failure:
   ├── Checkpointer.load() -- restore last good state
   └── Orchestrator.delegate() -- retry or escalate
       |
4. On completion:
   └── Return aggregated results
```

---

## Voice AI Pipeline

```
Microphone input (audio stream)
       |
1. VAD (src/processing/audio/vad.py)
   ├── Detect speech start -> begin STT
   ├── Detect speech end -> finalize STT
   └── Detect barge-in -> interrupt TTS playback
       |
2. STT (src/processing/audio/stt.py)
   └── Streaming transcription (partial results as speech continues)
       |
3. LLM (src/core/)
   └── Generate response (streaming tokens)
       |
4. TTS (src/processing/audio/tts.py)
   └── Streaming synthesis (start audio before full text is ready)
       |
5. RealtimeSession (src/processing/audio/realtime_session.py)
   └── Full-duplex orchestration: STT -> LLM -> TTS with overlap
       Target latency: VAD(50ms) + STT(200ms) + LLM(150ms) + TTS(100ms) = 500ms
```

---

## Gateway and Resilience

The gateway layer (`src/core/gateway/`) provides four resilience mechanisms:

**1. Cost/Latency-Aware Routing** (`router.py`)

Routes requests to the optimal provider based on configurable strategy:
- `round_robin` -- equal distribution
- `cost_aware` -- cheapest provider first
- `latency_aware` -- fastest provider first

**2. Fallback Chains** (`fallback.py`)

If the primary provider fails, automatically try the next in the chain:

```
openai -> anthropic -> local (Ollama)
```

Configured via `config/routing.yaml`:
```yaml
fallback:
  chain: [openai, anthropic, local]
```

**3. Circuit Breaker** (`circuit_breaker.py`)

After N consecutive failures, the circuit "opens" and skips the degraded provider for a recovery period:

```
CLOSED (normal) -> N failures -> OPEN (skip provider) -> timeout -> HALF_OPEN (test) -> success -> CLOSED
```

**4. Load Balancer** (`load_balancer.py`)

Distributes requests across multiple endpoints for the same provider (e.g., multiple Azure OpenAI deployments).

---

## Caching Strategy

Three independent tiers, checked in order:

```
Request -> ExactCache -> SemanticCache -> PromptCache -> LLM
              |               |               |
           Hash match    Embedding sim    Provider prefix
           (free)        (~0.001$/req)    (provider-side)
```

| Tier | Hit Rate | Cost | Best For |
|---|---|---|---|
| Exact | Low (5-15%) | Zero | Repeated identical queries |
| Semantic | Medium (20-40%) | Embedding call | Paraphrased queries |
| Prompt | Varies | Provider-managed | Long system prompts with shared prefixes |

Combined savings: 30-80% reduction in LLM API costs.

---

## Observability Pipeline

```
Every LLM call
       |
  ├── Tracer.start_span() -- OpenTelemetry distributed trace
  ├── TokenTracker.record() -- input/output token counts
  ├── CostTracker.record() -- dollar cost per request
  ├── LatencyMonitor.record() -- TTFT, total latency
  └── Dashboard.export() -- push to Prometheus/Grafana
```

Traces are correlated across the full request lifecycle: API -> Guardrails -> Cache -> RAG -> LLM -> Response. Each span carries `user_id`, `prompt_version`, `model`, and `feature` tags for cost attribution.

---

## Feedback and Data Flywheel

```
Production traffic
       |
1. User feedback -> FeedbackCollector
   ├── Thumbs up/down
   ├── Text corrections
   └── Comments
       |
2. Review -> Annotator
   └── Flag bad outputs, tag failure modes
       |
3. Build datasets -> DatasetBuilder
   └── Convert annotated data to training format
       |
4. Fine-tune -> fine_tuning/
   └── LoRA/QLoRA training with ExperimentTracker
       |
5. Evaluate -> evaluation/
   └── EvalGate checks quality before deployment
       |
6. Deploy improved model -> src/core/
   └── Register in model factory, update config
       |
7. Repeat (continuous improvement loop)
```

---

## Protocol Interoperability

### MCP (Model Context Protocol)

MCP allows your application to expose tools, resources, and prompts to any MCP-compatible host (Claude Desktop, Cursor, custom agents).

```
MCP Host (IDE, agent, app)
       |
  JSON-RPC (stdio / SSE / streamable-http)
       |
  MCPServer (src/protocols/mcp/server.py)
       |
  ├── tools/          registered via MCPToolRegistry
  ├── resources/       read-only data by URI
  └── prompts/         reusable prompt templates
```

### A2A (Agent-to-Agent)

A2A enables inter-agent communication across different frameworks and vendors.

```
External Agent
       |
  HTTP POST (JSON)
       |
  A2AServer (src/protocols/a2a/server.py)
       |
  ├── Receives tasks from external agents
  ├── AgentCard at /.well-known/agent.json
  └── Supports streaming, push notifications
```

---

## Security Model

Security is implemented across multiple layers, aligned to the OWASP Top 10 for LLM Applications:

| OWASP Risk | Mitigation | Location |
|---|---|---|
| LLM01: Prompt Injection | Input sanitization, injection detection | `guardrails/input_validators.py` |
| LLM02: Insecure Output | Output validation, format checks | `guardrails/output_validators.py` |
| LLM03: Training Data Poisoning | Dataset quality scoring | `feedback/quality_scorer.py` |
| LLM04: Model DoS | Rate limiting, token limits | `api/middleware.py`, `config/security.yaml` |
| LLM05: Supply Chain | Dependency scanning, version pinning | `config/security.yaml` |
| LLM06: Sensitive Info | PII detection, redaction in logs/traces | `guardrails/content_filter.py` |
| LLM07: Insecure Plugin | Tool allowlists, risk tiers, kill switch | `guardrails/tool_validator.py` |
| LLM08: Excessive Agency | HITL approval gates, tool call limits | `agents/hitl.py`, `config/security.yaml` |
| LLM09: Overreliance | Confidence scoring, source attribution | `rag/query_engine.py` |
| LLM10: Model Theft | API key rotation, vault integration | `config/security.yaml` |

---

## Extension Points

These are the intended places to add new functionality without modifying existing code:

| What you want to add | Where to add it | Pattern |
|---|---|---|
| New LLM provider | `src/core/new_client.py` | Implement `BaseLLM`, register in `model_factory.py` |
| New tool for agents | `src/agents/tools/` | Create tool function, register in `tool_validator.py` |
| New document loader | `src/rag/ingestion/` | Implement loader matching existing interface |
| New vector store | `src/rag/vector_store/` | Implement adapter matching existing interface |
| New storage backend | `src/storage/adapters/` | Implement `BaseStore` interface |
| New processing pipeline | `src/processing/` | Subclass `Pipeline`, add stages |
| New evaluation metric | `evaluation/offline/metrics/` | Implement metric function |
| New agent type | `src/agents/` | Subclass `BaseAgent`, register with orchestrator |
| New API endpoint | `src/api/routes.py` | Add async function, add schema to `schemas.py` |
| New guardrail | `src/guardrails/` | Add validator class |
| New cache tier | `src/cache/` | Implement cache class with `get`/`set` |
| New MCP tool | `src/protocols/mcp/tool_registry.py` | Register with `MCPToolRegistry` |

---

## Design Decisions

### Why a layered monolith, not microservices?

GenAI applications have extremely tight coupling between prompts, models, guardrails, and evaluation. Splitting these into microservices adds network latency (critical for streaming), deployment complexity, and distributed debugging overhead -- all for negligible scaling benefit at early-to-mid stage. The layered architecture gives you the modularity of microservices with the simplicity of a single deployment.

### Why config files instead of environment variables?

Environment variables are flat key-value strings. GenAI configuration is deeply nested (model parameters, fallback chains, chunking strategies, cache tiers). YAML preserves structure, supports comments, and is version-controllable. Environment variables are still used for secrets (API keys) via `.env`.

### Why abstract base classes instead of protocols/interfaces?

Python's `typing.Protocol` is structural (duck typing). `ABC` is nominal (explicit subclassing). For LLM providers, we want the explicit contract: if you implement `BaseLLM`, the type checker guarantees you have `generate`, `stream`, `chat`, and `count_tokens`. This prevents subtle runtime errors from missing methods.

### Why module-level functions in model_factory.py?

A factory class with static methods adds ceremony without value. Module-level functions with a module-level registry (`_PROVIDER_REGISTRY`) is simpler, more Pythonic, and equally testable. The factory pattern is still there -- just without the class wrapper.

### Why separate guardrails from API middleware?

Middleware is framework-specific (FastAPI). Guardrails are framework-agnostic validation logic. By separating them, guardrails can be applied to API requests, MCP tool calls, A2A task delegation, and internal agent actions -- all from the same code path.

### Why local checkpoints instead of using git?

Git is for version control of source code. Checkpoints are for rapid experimentation snapshots during development -- you might create 10 checkpoints in an hour while prototyping. They include data files, config changes, and generated artifacts that shouldn't pollute git history. Checkpoints are complementary to git, not a replacement.

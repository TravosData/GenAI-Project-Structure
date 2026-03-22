# API Reference

Complete reference for the GenAI Project Template REST API. All endpoints are served by FastAPI with automatic OpenAPI documentation at `/docs`.

---

## Table of Contents

- [Base URL](#base-url)
- [Authentication](#authentication)
- [Rate Limiting](#rate-limiting)
- [Endpoints](#endpoints)
  - [Health Check](#health-check)
  - [Chat Completion](#chat-completion)
  - [RAG Query](#rag-query)
  - [Feedback](#feedback)
- [Streaming](#streaming)
  - [Server-Sent Events (SSE)](#server-sent-events-sse)
  - [WebSocket](#websocket)
- [Error Handling](#error-handling)
- [Request/Response Schemas](#requestresponse-schemas)

---

## Base URL

```
http://localhost:8000
```

Start the server with:

```sh
make serve
# or
uvicorn src.api.routes:app --host 0.0.0.0 --port 8000 --reload
```

Auto-generated API docs are available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- OpenAPI JSON: `http://localhost:8000/openapi.json`

---

## Authentication

Authentication is handled by `AuthMiddleware` in `src/api/middleware.py`. The default implementation supports API key authentication via the `Authorization` header.

**Header format:**

```
Authorization: Bearer <your-api-key>
```

**Configuration** (`config/app.yaml`):

```yaml
api:
  auth:
    enabled: true
    method: api_key    # api_key | jwt | oauth2
```

**Disabling auth for development:**

Set `auth.enabled: false` in `config/app.yaml` or omit the `Authorization` header when auth is disabled.

**Implementing custom auth:**

Edit `AuthMiddleware.authenticate()` in `src/api/middleware.py` to add JWT validation, OAuth2 flows, or any custom logic.

---

## Rate Limiting

Rate limiting is enforced by `RateLimiter` in `src/api/middleware.py`.

**Default limits** (configurable in `config/security.yaml`):

| Limit | Default | Scope |
|---|---|---|
| Requests per minute | 60 | Per API key |
| Tokens per minute | 100,000 | Per API key |
| Max concurrent sessions | 100 | Global |

**Rate limit response:**

```http
HTTP/1.1 429 Too Many Requests
Content-Type: application/json
Retry-After: 12

{
  "error": "rate_limit_exceeded",
  "message": "Rate limit exceeded. Retry after 12 seconds.",
  "retry_after": 12
}
```

---

## Endpoints

### Health Check

Check if the API server is running and healthy.

**Request:**

```
GET /health
```

**Response:**

```json
{
  "status": "ok"
}
```

**curl:**

```sh
curl http://localhost:8000/health
```

**Status codes:**

| Code | Meaning |
|---|---|
| 200 | Server is healthy |
| 503 | Server is starting up or unhealthy |

---

### Chat Completion

Send a conversation to the LLM and receive a completion. Supports both synchronous and streaming responses.

**Request:**

```
POST /chat
Content-Type: application/json
Authorization: Bearer <api-key>
```

**Request body:**

```json
{
  "messages": [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Explain RAG in one sentence."}
  ],
  "model": "default",
  "temperature": 0.7,
  "max_tokens": 1024,
  "stream": false
}
```

**Request fields:**

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `messages` | `array[object]` | Yes | -- | Conversation messages. Each has `role` ("system", "user", "assistant") and `content` (string). |
| `model` | `string` | No | `"default"` | Model identifier. `"default"` uses `config/models.yaml` default provider. |
| `temperature` | `float` | No | `0.7` | Sampling temperature (0.0 = deterministic, 2.0 = creative). |
| `max_tokens` | `int or null` | No | `null` | Maximum tokens in the response. `null` uses the model's default. |
| `stream` | `bool` | No | `false` | If `true`, response is streamed via SSE. |

**Response (non-streaming):**

```json
{
  "id": "chatcmpl-abc123",
  "content": "RAG retrieves relevant documents and uses them as context for the LLM to generate grounded answers.",
  "model": "gpt-4o",
  "usage": {
    "prompt_tokens": 28,
    "completion_tokens": 22,
    "total_tokens": 50
  }
}
```

**Response fields:**

| Field | Type | Description |
|---|---|---|
| `id` | `string` | Unique response identifier (use for feedback). |
| `content` | `string` | Generated text. |
| `model` | `string` | Model that generated the response. |
| `usage` | `object` | Token usage breakdown. |

**curl (non-streaming):**

```sh
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your-api-key" \
  -d '{
    "messages": [
      {"role": "user", "content": "What is a vector database?"}
    ],
    "temperature": 0.5
  }'
```

**curl (streaming):**

```sh
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your-api-key" \
  -N \
  -d '{
    "messages": [
      {"role": "user", "content": "What is a vector database?"}
    ],
    "stream": true
  }'
```

**Status codes:**

| Code | Meaning |
|---|---|
| 200 | Success |
| 400 | Invalid request body |
| 401 | Missing or invalid API key |
| 422 | Blocked by input guardrails (injection detected, PII found, etc.) |
| 429 | Rate limit exceeded |
| 500 | Internal server error |
| 503 | All LLM providers unavailable (circuit breaker open) |

---

### RAG Query

Query your knowledge base using retrieval-augmented generation. Documents must be ingested first via `make ingest`.

**Request:**

```
POST /query
Content-Type: application/json
Authorization: Bearer <api-key>
```

**Request body:**

```json
{
  "question": "How does the fallback chain work?",
  "top_k": 5,
  "filters": {
    "source": "architecture.md",
    "date_after": "2025-01-01"
  }
}
```

**Request fields:**

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `question` | `string` | Yes | -- | Natural language question. |
| `top_k` | `int` | No | `5` | Number of source chunks to retrieve. |
| `filters` | `object` | No | `{}` | Metadata filters applied during retrieval (source, date, tags, etc.). |

**Response:**

```json
{
  "answer": "The fallback chain tries LLM providers in sequence. If OpenAI fails, it tries Anthropic, then falls back to a local model. Configure the chain in config/routing.yaml.",
  "sources": [
    {
      "content": "If the primary provider fails, automatically try the next...",
      "metadata": {
        "source": "docs/architecture.md",
        "chunk_id": "arch-042",
        "score": 0.94
      }
    },
    {
      "content": "fallback:\n  chain: [openai, anthropic, local]",
      "metadata": {
        "source": "config/routing.yaml",
        "chunk_id": "cfg-007",
        "score": 0.89
      }
    }
  ],
  "confidence": 0.92
}
```

**Response fields:**

| Field | Type | Description |
|---|---|---|
| `answer` | `string` | Generated answer grounded in retrieved sources. |
| `sources` | `array[object]` | Retrieved source chunks with content, metadata, and relevance score. |
| `confidence` | `float` | Overall confidence score (0.0-1.0). |

**curl:**

```sh
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your-api-key" \
  -d '{
    "question": "How do I add a new LLM provider?",
    "top_k": 3
  }'
```

**Status codes:**

| Code | Meaning |
|---|---|
| 200 | Success |
| 400 | Invalid request body or empty question |
| 401 | Missing or invalid API key |
| 422 | Blocked by guardrails |
| 429 | Rate limit exceeded |
| 500 | Internal error (retrieval or generation failure) |

---

### Feedback

Submit user feedback on a response. Feedback feeds into the data flywheel for continuous improvement.

**Request:**

```
POST /feedback
Content-Type: application/json
Authorization: Bearer <api-key>
```

**Request body:**

```json
{
  "request_id": "chatcmpl-abc123",
  "rating": "thumbs_down",
  "correction": "The answer should mention that circuit breakers also play a role.",
  "comment": "Incomplete answer, missing circuit breaker details."
}
```

**Request fields:**

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `request_id` | `string` | Yes | -- | The `id` from the original chat/query response. |
| `rating` | `string` | Yes | -- | One of: `"thumbs_up"`, `"thumbs_down"`, or `"1"`-`"5"`. |
| `correction` | `string or null` | No | `null` | User-provided corrected answer. |
| `comment` | `string or null` | No | `null` | Free-text comment explaining the feedback. |

**Response:**

```json
{
  "status": "recorded",
  "feedback_id": "fb-xyz789"
}
```

**curl:**

```sh
curl -X POST http://localhost:8000/feedback \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your-api-key" \
  -d '{
    "request_id": "chatcmpl-abc123",
    "rating": "thumbs_up"
  }'
```

**Status codes:**

| Code | Meaning |
|---|---|
| 200 | Feedback recorded |
| 400 | Invalid request body or unknown request_id |
| 401 | Missing or invalid API key |
| 429 | Rate limit exceeded |

---

## Streaming

### Server-Sent Events (SSE)

Set `"stream": true` in the chat request body. The response is a stream of SSE events, each containing a token chunk.

**Event format:**

```
data: {"token": "The", "index": 0}

data: {"token": " fallback", "index": 1}

data: {"token": " chain", "index": 2}

data: [DONE]

```

Each `data:` line is followed by two newlines. The stream ends with `data: [DONE]`.

**Python client example:**

```python
import httpx

with httpx.stream(
    "POST",
    "http://localhost:8000/chat",
    json={"messages": [{"role": "user", "content": "Hello"}], "stream": True},
    headers={"Authorization": "Bearer your-api-key"},
) as response:
    for line in response.iter_lines():
        if line.startswith("data: ") and line != "data: [DONE]":
            print(line[6:], end="", flush=True)
```

**JavaScript client example:**

```javascript
const response = await fetch("http://localhost:8000/chat", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
    "Authorization": "Bearer your-api-key",
  },
  body: JSON.stringify({
    messages: [{ role: "user", content: "Hello" }],
    stream: true,
  }),
});

const reader = response.body.getReader();
const decoder = new TextDecoder();

while (true) {
  const { done, value } = await reader.read();
  if (done) break;
  const text = decoder.decode(value);
  // Parse SSE events from text
  for (const line of text.split("\n")) {
    if (line.startsWith("data: ") && line !== "data: [DONE]") {
      process.stdout.write(JSON.parse(line.slice(6)).token);
    }
  }
}
```

### WebSocket

For bidirectional streaming (e.g., voice AI, real-time chat), connect via WebSocket.

**Endpoint:**

```
ws://localhost:8000/ws/chat
```

**Message format (client to server):**

```json
{
  "type": "message",
  "content": "What is RAG?",
  "conversation_id": "conv-123"
}
```

**Message format (server to client):**

```json
{
  "type": "token",
  "content": "RAG",
  "index": 0
}
```

```json
{
  "type": "done",
  "usage": {"prompt_tokens": 12, "completion_tokens": 45}
}
```

**Python client example:**

```python
import asyncio
import websockets
import json

async def chat():
    async with websockets.connect("ws://localhost:8000/ws/chat") as ws:
        await ws.send(json.dumps({
            "type": "message",
            "content": "What is a vector database?",
        }))

        async for message in ws:
            data = json.loads(message)
            if data["type"] == "token":
                print(data["content"], end="", flush=True)
            elif data["type"] == "done":
                print()
                break

asyncio.run(chat())
```

---

## Error Handling

All error responses follow a consistent JSON format:

```json
{
  "error": "error_code",
  "message": "Human-readable description of the error.",
  "details": {}
}
```

### Error Codes

| Code | HTTP Status | Description |
|---|---|---|
| `invalid_request` | 400 | Malformed JSON, missing required fields |
| `unauthorized` | 401 | Missing or invalid authentication credentials |
| `guardrail_blocked` | 422 | Input blocked by guardrails (injection, PII, policy violation) |
| `rate_limit_exceeded` | 429 | Too many requests (see `Retry-After` header) |
| `provider_unavailable` | 503 | All LLM providers are down or circuit breakers are open |
| `internal_error` | 500 | Unexpected server error |

### Guardrail Block Response

When guardrails block a request, the response includes the specific reason:

```json
{
  "error": "guardrail_blocked",
  "message": "Request blocked by input guardrails.",
  "details": {
    "violations": [
      {"type": "injection_detected", "confidence": 0.95},
      {"type": "pii_found", "fields": ["email", "phone"]}
    ]
  }
}
```

---

## Request/Response Schemas

Full schema definitions are in `src/api/schemas.py`. Here is the complete reference:

### ChatRequest

```python
@dataclass
class ChatRequest:
    messages: list[dict]       # [{"role": "user", "content": "..."}]
    model: str = "default"     # Model identifier or "default"
    temperature: float = 0.7   # 0.0 to 2.0
    max_tokens: int | None = None
    stream: bool = False
```

### ChatResponse

```python
@dataclass
class ChatResponse:
    id: str = ""               # Unique response ID
    content: str = ""          # Generated text
    model: str = ""            # Model used
    usage: dict = {}           # {"prompt_tokens": N, "completion_tokens": N, "total_tokens": N}
```

### QueryRequest

```python
@dataclass
class QueryRequest:
    question: str = ""         # Natural language question
    top_k: int = 5             # Number of chunks to retrieve
    filters: dict = {}         # Metadata filters {"source": "...", "date_after": "..."}
```

### QueryResponse

```python
@dataclass
class QueryResponse:
    answer: str = ""           # Generated answer
    sources: list[dict] = []   # Retrieved source chunks with scores
    confidence: float = 0.0    # Overall confidence (0.0-1.0)
```

### FeedbackRequest

```python
@dataclass
class FeedbackRequest:
    request_id: str = ""       # ID from original response
    rating: str = ""           # "thumbs_up", "thumbs_down", or "1"-"5"
    correction: str | None = None
    comment: str | None = None
```

.PHONY: install install-all dev lint format test test-integration test-e2e test-all serve ingest eval eval-gate mcp-serve clean docker-build docker-up docker-down checkpoint checkpoint-list checkpoint-rollback checkpoint-status

# ── Setup ──────────────────────────────────────
install:
	pip install -e .

install-all:
	pip install -e ".[all,dev]"

dev:
	pip install -e ".[dev]"
	pre-commit install

# ── Code Quality ───────────────────────────────
lint:
	ruff check src/ tests/
	ruff format --check src/ tests/
	mypy src/

format:
	ruff check --fix src/ tests/
	ruff format src/ tests/

# ── Testing ────────────────────────────────────
test:
	pytest tests/unit/ -v

test-integration:
	pytest tests/integration/ -v

test-e2e:
	pytest tests/e2e/ -v

test-all:
	pytest tests/ -v --cov=src --cov-report=html

# ── Application ────────────────────────────────
serve:
	uvicorn src.api.routes:app --host 0.0.0.0 --port 8000 --reload

ingest:
	python scripts/ingest.py

# ── Evaluation ─────────────────────────────────
eval:
	python evaluation/offline/run_eval.py

eval-gate:
	python evaluation/offline/run_eval.py --gate

# ── Protocols ──────────────────────────────────
mcp-serve:
	python -c "from src.protocols.mcp.server import MCPServer; server = MCPServer('genai-app-mcp'); import asyncio; asyncio.run(server.start())"

# ── Docker ─────────────────────────────────────
docker-build:
	docker build -f deploy/Dockerfile -t genai-app .

docker-up:
	docker compose -f deploy/docker-compose.yml up -d

docker-down:
	docker compose -f deploy/docker-compose.yml down

# ── Checkpoints ────────────────────────────────
checkpoint:
	python scripts/checkpoint.py create $(MSG)

checkpoint-list:
	python scripts/checkpoint.py list

checkpoint-rollback:
	python scripts/checkpoint.py rollback $(CP) -y

checkpoint-status:
	python scripts/checkpoint.py status

# ── Cleanup ────────────────────────────────────
clean:
	python -c "import shutil, pathlib; [shutil.rmtree(p) for p in pathlib.Path('.').rglob('__pycache__')]"
	python -c "import shutil, pathlib; [shutil.rmtree(p) for p in pathlib.Path('.').rglob('.pytest_cache')]"
	python -c "import shutil, pathlib; [shutil.rmtree(p, ignore_errors=True) for p in [pathlib.Path(d) for d in ('dist','build','htmlcov')] if p.exists()]; [shutil.rmtree(p) for p in pathlib.Path('.').glob('*.egg-info')]; pathlib.Path('.coverage').unlink(missing_ok=True)"

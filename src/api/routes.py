"""FastAPI endpoint definitions."""

# from fastapi import APIRouter, Depends
# router = APIRouter()


async def health():
    """Health check endpoint."""
    return {"status": "ok"}


async def chat(request: dict) -> dict:
    """Chat completion endpoint."""
    raise NotImplementedError


async def query(request: dict) -> dict:
    """RAG query endpoint."""
    raise NotImplementedError


async def feedback(request: dict) -> dict:
    """Submit user feedback on a response."""
    raise NotImplementedError

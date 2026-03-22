"""Factory for creating LLM clients based on configuration."""

from typing import Any

from src.core.base_llm import BaseLLM


_PROVIDER_REGISTRY: dict[str, type[BaseLLM]] = {}


def register_provider(name: str, cls: type[BaseLLM]) -> None:
    """Register an LLM provider class by name."""
    _PROVIDER_REGISTRY[name] = cls


def create_client(provider: str, **kwargs: Any) -> BaseLLM:
    """Create an LLM client instance from config.

    Usage:
        client = create_client("openai", model="gpt-4o", temperature=0.7)
    """
    if provider not in _PROVIDER_REGISTRY:
        raise ValueError(f"Unknown provider: {provider}. Registered: {list(_PROVIDER_REGISTRY)}")
    return _PROVIDER_REGISTRY[provider](**kwargs)


def get_default_client(config: dict) -> BaseLLM:
    """Create the default client from app configuration."""
    provider = config.get("default_provider", "openai")
    provider_config = config.get("providers", {}).get(provider, {})
    return create_client(provider, **provider_config)

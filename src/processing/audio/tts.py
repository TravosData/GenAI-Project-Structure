"""Text-to-Speech: convert text to audio with streaming support."""

from typing import Any, AsyncIterator


class TTSProvider:
    """Text-to-speech abstraction supporting both batch and streaming synthesis."""

    def __init__(self, provider: str = "openai", voice: str = "alloy",
                 output_format: str = "mp3") -> None:
        self.provider = provider
        self.voice = voice
        self.output_format = output_format

    async def synthesize(self, text: str, **kwargs: Any) -> bytes:
        """Convert text to audio. Returns audio bytes."""
        raise NotImplementedError

    async def synthesize_stream(self, text_stream: AsyncIterator[str]) -> AsyncIterator[bytes]:
        """Streaming synthesis: start producing audio as text tokens arrive.
        Enables LLM token -> TTS overlap for low-latency voice responses."""
        raise NotImplementedError

    async def save(self, text: str, output_path: str, **kwargs: Any) -> str:
        """Synthesize and save audio to a file. Returns the file path."""
        raise NotImplementedError

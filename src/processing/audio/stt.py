"""Speech-to-Text: convert audio input to text with streaming support."""

from typing import Any, AsyncIterator


class STTProvider:
    """Speech-to-text abstraction supporting both batch and streaming transcription."""

    def __init__(self, provider: str = "whisper", model: str = "large-v3",
                 language: str = "en") -> None:
        self.provider = provider
        self.model = model
        self.language = language

    async def transcribe(self, audio_path: str, **kwargs: Any) -> dict:
        """Transcribe an audio file. Returns {'text': ..., 'segments': [...]}."""
        raise NotImplementedError

    async def transcribe_stream(self, audio_stream: AsyncIterator[bytes]) -> AsyncIterator[dict]:
        """Streaming transcription: yield partial results as audio chunks arrive."""
        raise NotImplementedError

    async def transcribe_bytes(self, audio_data: bytes, format: str = "wav") -> dict:
        """Transcribe raw audio bytes."""
        raise NotImplementedError

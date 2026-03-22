"""Voice Activity Detection: detect speech segments and silence in audio streams."""

from typing import AsyncIterator
from dataclasses import dataclass


@dataclass
class SpeechSegment:
    start_ms: float
    end_ms: float
    is_speech: bool
    confidence: float = 1.0


class VAD:
    """Voice Activity Detection for identifying when a user is speaking.

    Critical for:
    - Turn-taking in conversational AI
    - Barge-in detection (user interrupts the agent)
    - Reducing unnecessary STT processing on silence
    """

    def __init__(self, sensitivity: float = 0.5, min_speech_ms: int = 250,
                 min_silence_ms: int = 500) -> None:
        self.sensitivity = sensitivity
        self.min_speech_ms = min_speech_ms
        self.min_silence_ms = min_silence_ms

    async def detect(self, audio_data: bytes) -> list[SpeechSegment]:
        """Detect speech segments in a complete audio buffer."""
        raise NotImplementedError

    async def detect_stream(self, audio_stream: AsyncIterator[bytes]) -> AsyncIterator[SpeechSegment]:
        """Real-time VAD on a streaming audio input."""
        raise NotImplementedError

    def is_barge_in(self, user_segment: SpeechSegment, agent_playing: bool) -> bool:
        """Detect if the user is interrupting the agent's response."""
        return agent_playing and user_segment.is_speech

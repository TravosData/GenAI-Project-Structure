"""Realtime voice session: orchestrate STT -> LLM -> TTS with streaming overlap."""

from typing import Any, AsyncIterator
from dataclasses import dataclass, field


@dataclass
class LatencyBudget:
    """Target latency budget for each pipeline stage (milliseconds)."""
    vad_ms: int = 50
    stt_ms: int = 200
    llm_first_token_ms: int = 150
    tts_first_chunk_ms: int = 100
    total_target_ms: int = 500


class RealtimeSession:
    """Orchestrate a full-duplex voice conversation: STT -> LLM -> TTS.

    Manages:
    - Streaming overlap (start TTS while LLM is still generating)
    - Barge-in handling (user interrupts agent)
    - Turn-taking state
    - Per-stage latency tracking against budgets
    """

    def __init__(self, session_id: str, stt: Any = None, tts: Any = None,
                 llm: Any = None, vad: Any = None,
                 latency_budget: LatencyBudget | None = None) -> None:
        self.session_id = session_id
        self.stt = stt
        self.tts = tts
        self.llm = llm
        self.vad = vad
        self.latency_budget = latency_budget or LatencyBudget()
        self.is_agent_speaking = False
        self.turn_count = 0

    async def process_audio_chunk(self, chunk: bytes) -> AsyncIterator[bytes]:
        """Process an incoming audio chunk through the full pipeline.
        Yields audio response chunks for streaming playback."""
        raise NotImplementedError

    async def handle_barge_in(self) -> None:
        """Stop current agent output and listen to the user."""
        self.is_agent_speaking = False

    async def start(self, audio_input: AsyncIterator[bytes]) -> AsyncIterator[bytes]:
        """Start the realtime session loop."""
        raise NotImplementedError

    async def end(self) -> dict:
        """End the session and return summary metrics."""
        return {
            "session_id": self.session_id,
            "turn_count": self.turn_count,
        }

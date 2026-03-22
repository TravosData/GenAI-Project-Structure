"""Video frame and scene extraction for multimodal processing."""

from typing import Any
from pathlib import Path
from dataclasses import dataclass


@dataclass
class VideoFrame:
    timestamp_ms: float
    frame_index: int
    image_data: bytes | None = None
    image_path: str = ""


@dataclass
class VideoScene:
    start_ms: float
    end_ms: float
    frames: list[VideoFrame] | None = None
    description: str = ""


class VideoExtractor:
    """Extract frames, scenes, and metadata from video for multimodal LLM processing."""

    def __init__(self, fps_sample_rate: float = 1.0, max_frames: int = 100) -> None:
        self.fps_sample_rate = fps_sample_rate
        self.max_frames = max_frames

    async def extract_frames(self, video_path: str | Path,
                             interval_seconds: float | None = None) -> list[VideoFrame]:
        """Extract frames at regular intervals from a video."""
        raise NotImplementedError

    async def detect_scenes(self, video_path: str | Path) -> list[VideoScene]:
        """Detect scene boundaries in a video."""
        raise NotImplementedError

    async def extract_audio(self, video_path: str | Path, output_path: str | None = None) -> str:
        """Extract the audio track from a video file."""
        raise NotImplementedError

    async def get_metadata(self, video_path: str | Path) -> dict[str, Any]:
        """Get video metadata (duration, resolution, fps, codec)."""
        raise NotImplementedError

    async def extract_keyframes(self, video_path: str | Path, max_frames: int = 10) -> list[VideoFrame]:
        """Extract keyframes representing major visual changes."""
        raise NotImplementedError

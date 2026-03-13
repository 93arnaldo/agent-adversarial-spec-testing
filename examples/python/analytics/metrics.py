"""
Conversation metrics collector.

Tracks interruptions, agent/user talk time, and silence during a voice
session. Designed to be fed events from AgentSession callbacks.

Stateful module — instance is created per session.
"""
import time
from dataclasses import dataclass, field


@dataclass
class ConversationMetrics:
    """Collects and computes metrics for a single voice session."""

    _interruption_count: int = field(default=0, init=False)
    _agent_talk_seconds: float = field(default=0.0, init=False)
    _user_talk_seconds: float = field(default=0.0, init=False)
    _silence_seconds: float = field(default=0.0, init=False)

    _current_speaker: str | None = field(default=None, init=False)
    _speaker_start: float | None = field(default=None, init=False)
    _session_start: float | None = field(default=None, init=False)
    _session_end: float | None = field(default=None, init=False)

    def start_session(self) -> None:
        """Mark the beginning of the conversation.

        Raises:
            RuntimeError: If the session has already been started.
        """
        if self._session_start is not None:
            raise RuntimeError("Session already started")
        self._session_start = time.monotonic()

    def end_session(self) -> None:
        """Mark the end of the conversation. Finalises any active speaker segment.

        Raises:
            RuntimeError: If the session has not been started or already ended.
        """
        if self._session_start is None:
            raise RuntimeError("Session not started")
        if self._session_end is not None:
            raise RuntimeError("Session already ended")

        # Close any open speaker segment
        if self._current_speaker is not None:
            self._close_segment()

        self._session_end = time.monotonic()

    def record_agent_speaking(self) -> None:
        """Record that the agent started speaking.

        If the user was speaking, this counts as an interruption by the agent.

        Raises:
            RuntimeError: If the session is not active.
        """
        self._ensure_active()

        if self._current_speaker == "user":
            self._interruption_count += 1

        if self._current_speaker is not None:
            self._close_segment()

        self._current_speaker = "agent"
        self._speaker_start = time.monotonic()

    def record_user_speaking(self) -> None:
        """Record that the user started speaking.

        If the agent was speaking, this counts as an interruption by the user.

        Raises:
            RuntimeError: If the session is not active.
        """
        self._ensure_active()

        if self._current_speaker == "agent":
            self._interruption_count += 1

        if self._current_speaker is not None:
            self._close_segment()

        self._current_speaker = "user"
        self._speaker_start = time.monotonic()

    def record_silence(self) -> None:
        """Record that neither party is speaking.

        Raises:
            RuntimeError: If the session is not active.
        """
        self._ensure_active()

        if self._current_speaker is not None:
            self._close_segment()

        self._current_speaker = "silence"
        self._speaker_start = time.monotonic()

    @property
    def interruption_count(self) -> int:
        """Total number of interruptions (either party interrupting the other)."""
        return self._interruption_count

    @property
    def agent_talk_seconds(self) -> float:
        """Cumulative seconds the agent spent speaking."""
        return round(self._agent_talk_seconds, 2)

    @property
    def user_talk_seconds(self) -> float:
        """Cumulative seconds the user spent speaking."""
        return round(self._user_talk_seconds, 2)

    @property
    def silence_seconds(self) -> float:
        """Cumulative seconds of silence."""
        return round(self._silence_seconds, 2)

    @property
    def session_duration(self) -> float:
        """Total session duration in seconds. Returns 0.0 if not started.

        If the session is still active, returns elapsed time so far.
        """
        if self._session_start is None:
            return 0.0
        end = self._session_end or time.monotonic()
        return round(end - self._session_start, 2)

    def summary(self) -> dict:
        """Return a dict summary of all metrics.

        Returns:
            Dict with keys: interruptions, agent_talk_s, user_talk_s,
            silence_s, duration_s.
        """
        return {
            "interruptions": self.interruption_count,
            "agent_talk_s": self.agent_talk_seconds,
            "user_talk_s": self.user_talk_seconds,
            "silence_s": self.silence_seconds,
            "duration_s": self.session_duration,
        }

    def _ensure_active(self) -> None:
        if self._session_start is None:
            raise RuntimeError("Session not started")
        if self._session_end is not None:
            raise RuntimeError("Session already ended")

    def _close_segment(self) -> None:
        if self._speaker_start is None:
            return
        elapsed = time.monotonic() - self._speaker_start
        if self._current_speaker == "agent":
            self._agent_talk_seconds += elapsed
        elif self._current_speaker == "user":
            self._user_talk_seconds += elapsed
        elif self._current_speaker == "silence":
            self._silence_seconds += elapsed
        self._current_speaker = None
        self._speaker_start = None

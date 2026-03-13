# Spec: analytics/metrics.py

## Purpose
Tracks interruptions, agent/user talk time, and silence during a single voice session. Stateful — one instance per session.

## Exports

### ConversationMetrics (dataclass)
**Does:** Collects timing and event data for a single voice conversation.

#### start_session()
**Does:** Marks the beginning of the conversation.
**Raises:** `RuntimeError` if the session has already been started.
**Invariants:** Must be called exactly once before any recording methods.

#### end_session()
**Does:** Marks the end of the conversation. Finalises any active speaker segment.
**Raises:** `RuntimeError` if the session has not been started. `RuntimeError` if the session has already been ended.
**Invariants:** After calling, no further recording methods may be called.

#### record_agent_speaking()
**Does:** Records that the agent started speaking. If the user was speaking, increments the interruption count.
**Raises:** `RuntimeError` if session is not active (not started, or already ended).

#### record_user_speaking()
**Does:** Records that the user started speaking. If the agent was speaking, increments the interruption count.
**Raises:** `RuntimeError` if session is not active.

#### record_silence()
**Does:** Records that neither party is speaking.
**Raises:** `RuntimeError` if session is not active.

#### interruption_count (property, int)
**Returns:** Total number of interruptions. An interruption occurs when one party starts speaking while the other is already speaking.
**Invariants:** Always non-negative. Zero at initialisation. Incremented by one per interruption event.

#### agent_talk_seconds (property, float)
**Returns:** Cumulative seconds the agent spent speaking, rounded to 2 decimal places.
**Invariants:** Always non-negative. Zero at initialisation.

#### user_talk_seconds (property, float)
**Returns:** Cumulative seconds the user spent speaking, rounded to 2 decimal places.
**Invariants:** Always non-negative. Zero at initialisation.

#### silence_seconds (property, float)
**Returns:** Cumulative seconds of silence, rounded to 2 decimal places.
**Invariants:** Always non-negative. Zero at initialisation.

#### session_duration (property, float)
**Returns:** Total session duration in seconds, rounded to 2 decimal places. Returns 0.0 if the session has not been started. If the session is active, returns elapsed time so far.

#### summary() -> dict
**Returns:** A dict with keys: `interruptions` (int), `agent_talk_s` (float), `user_talk_s` (float), `silence_s` (float), `duration_s` (float).
**Invariants:** All numeric values are non-negative. Keys are always present.

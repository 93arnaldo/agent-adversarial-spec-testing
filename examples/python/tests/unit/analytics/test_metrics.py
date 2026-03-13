"""
Adversarial tests for analytics/metrics.py
Written from: docs/spec/analytics-metrics.md
"""
import time

import pytest

from analytics.metrics import ConversationMetrics


class TestSessionLifecycle:
    def test_start_session_allows_recording(self) -> None:
        m = ConversationMetrics()
        m.start_session()
        m.record_agent_speaking()  # should not raise

    def test_double_start_raises(self) -> None:
        m = ConversationMetrics()
        m.start_session()
        with pytest.raises(RuntimeError, match="already started"):
            m.start_session()

    def test_end_before_start_raises(self) -> None:
        m = ConversationMetrics()
        with pytest.raises(RuntimeError, match="not started"):
            m.end_session()

    def test_double_end_raises(self) -> None:
        m = ConversationMetrics()
        m.start_session()
        m.end_session()
        with pytest.raises(RuntimeError, match="already ended"):
            m.end_session()

    def test_recording_before_start_raises(self) -> None:
        m = ConversationMetrics()
        with pytest.raises(RuntimeError, match="not started"):
            m.record_agent_speaking()

    def test_recording_after_end_raises(self) -> None:
        m = ConversationMetrics()
        m.start_session()
        m.end_session()
        with pytest.raises(RuntimeError, match="already ended"):
            m.record_user_speaking()

    def test_silence_recording_after_end_raises(self) -> None:
        m = ConversationMetrics()
        m.start_session()
        m.end_session()
        with pytest.raises(RuntimeError, match="already ended"):
            m.record_silence()


class TestInterruptionCounting:
    def test_zero_interruptions_at_init(self) -> None:
        m = ConversationMetrics()
        assert m.interruption_count == 0

    def test_user_interrupts_agent(self) -> None:
        m = ConversationMetrics()
        m.start_session()
        m.record_agent_speaking()
        m.record_user_speaking()  # interruption
        assert m.interruption_count == 1

    def test_agent_interrupts_user(self) -> None:
        m = ConversationMetrics()
        m.start_session()
        m.record_user_speaking()
        m.record_agent_speaking()  # interruption
        assert m.interruption_count == 1

    def test_silence_between_speakers_no_interruption(self) -> None:
        m = ConversationMetrics()
        m.start_session()
        m.record_agent_speaking()
        m.record_silence()
        m.record_user_speaking()
        assert m.interruption_count == 0

    def test_same_speaker_twice_no_interruption(self) -> None:
        m = ConversationMetrics()
        m.start_session()
        m.record_agent_speaking()
        m.record_agent_speaking()
        assert m.interruption_count == 0

    def test_multiple_interruptions_accumulate(self) -> None:
        m = ConversationMetrics()
        m.start_session()
        m.record_agent_speaking()
        m.record_user_speaking()   # +1
        m.record_agent_speaking()  # +1
        m.record_user_speaking()   # +1
        assert m.interruption_count == 3


class TestTalkTimeMeasurement:
    def test_zero_at_init(self) -> None:
        m = ConversationMetrics()
        assert m.agent_talk_seconds == 0.0
        assert m.user_talk_seconds == 0.0
        assert m.silence_seconds == 0.0

    def test_agent_talk_time_accumulates(self) -> None:
        m = ConversationMetrics()
        m.start_session()
        m.record_agent_speaking()
        time.sleep(0.05)
        m.record_silence()
        assert m.agent_talk_seconds > 0.0

    def test_user_talk_time_accumulates(self) -> None:
        m = ConversationMetrics()
        m.start_session()
        m.record_user_speaking()
        time.sleep(0.05)
        m.record_silence()
        assert m.user_talk_seconds > 0.0

    def test_silence_time_accumulates(self) -> None:
        m = ConversationMetrics()
        m.start_session()
        m.record_silence()
        time.sleep(0.05)
        m.record_agent_speaking()
        assert m.silence_seconds > 0.0

    def test_end_session_finalises_active_segment(self) -> None:
        m = ConversationMetrics()
        m.start_session()
        m.record_agent_speaking()
        time.sleep(0.05)
        m.end_session()
        assert m.agent_talk_seconds > 0.0

    def test_times_are_rounded_to_two_decimals(self) -> None:
        m = ConversationMetrics()
        m.start_session()
        m.record_agent_speaking()
        time.sleep(0.01)
        m.end_session()
        # Check string representation has at most 2 decimal places
        s = str(m.agent_talk_seconds)
        if "." in s:
            assert len(s.split(".")[1]) <= 2


class TestSessionDuration:
    def test_zero_before_start(self) -> None:
        m = ConversationMetrics()
        assert m.session_duration == 0.0

    def test_positive_while_active(self) -> None:
        m = ConversationMetrics()
        m.start_session()
        time.sleep(0.05)
        assert m.session_duration > 0.0

    def test_fixed_after_end(self) -> None:
        m = ConversationMetrics()
        m.start_session()
        time.sleep(0.05)
        m.end_session()
        d1 = m.session_duration
        time.sleep(0.05)
        d2 = m.session_duration
        assert d1 == d2  # should not grow after end


class TestSummary:
    def test_summary_has_all_required_keys(self) -> None:
        m = ConversationMetrics()
        m.start_session()
        m.end_session()
        s = m.summary()
        assert set(s.keys()) == {
            "interruptions", "agent_talk_s", "user_talk_s", "silence_s", "duration_s"
        }

    def test_summary_values_are_non_negative(self) -> None:
        m = ConversationMetrics()
        m.start_session()
        m.record_agent_speaking()
        time.sleep(0.01)
        m.end_session()
        s = m.summary()
        for v in s.values():
            assert v >= 0

    def test_summary_before_start(self) -> None:
        m = ConversationMetrics()
        s = m.summary()
        assert s["interruptions"] == 0
        assert s["duration_s"] == 0.0

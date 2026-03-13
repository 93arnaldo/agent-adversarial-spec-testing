"""
Adversarial tests for config/settings.py
Written from: docs/spec/config-settings.md
"""
import pytest

from config.settings import AppEnv, Settings, _require, load_settings
from shared.errors import SettingsError


class TestAppEnv:
    def test_all_four_values_exist(self) -> None:
        assert set(AppEnv) == {AppEnv.LOCAL, AppEnv.TEST, AppEnv.STAGING, AppEnv.PRODUCTION}

    def test_values_are_lowercase_strings(self) -> None:
        for env in AppEnv:
            assert env.value == env.value.lower()
            assert isinstance(env.value, str)


class TestSettingsProperties:
    def test_is_production_true_only_for_production(self) -> None:
        for env in AppEnv:
            s = _make_settings(app_env=env)
            if env == AppEnv.PRODUCTION:
                assert s.is_production is True
            else:
                assert s.is_production is False

    def test_is_test_true_only_for_test(self) -> None:
        for env in AppEnv:
            s = _make_settings(app_env=env)
            if env == AppEnv.TEST:
                assert s.is_test is True
            else:
                assert s.is_test is False

    def test_is_production_and_is_test_mutually_exclusive(self) -> None:
        for env in AppEnv:
            s = _make_settings(app_env=env)
            assert not (s.is_production and s.is_test)

    def test_settings_is_frozen(self) -> None:
        s = _make_settings()
        with pytest.raises(AttributeError, match="frozen"):
            s.app_env = AppEnv.LOCAL  # type: ignore[misc]


class TestRequire:
    def test_returns_value_when_present(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("TEST_VAR", "hello")
        assert _require("TEST_VAR") == "hello"

    def test_raises_when_var_absent(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("TEST_VAR", raising=False)
        with pytest.raises(SettingsError, match="TEST_VAR"):
            _require("TEST_VAR")

    def test_raises_when_var_empty(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("TEST_VAR", "")
        with pytest.raises(SettingsError, match="TEST_VAR"):
            _require("TEST_VAR")

    def test_raises_when_var_whitespace_only(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("TEST_VAR", "   ")
        with pytest.raises(SettingsError, match="TEST_VAR"):
            _require("TEST_VAR")

    def test_zero_string_is_valid(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """'0' is a valid value — must not be treated as falsy."""
        monkeypatch.setenv("TEST_VAR", "0")
        assert _require("TEST_VAR") == "0"


class TestLoadSettings:
    def test_loads_all_fields_when_env_complete(self, monkeypatch: pytest.MonkeyPatch) -> None:
        _set_complete_env(monkeypatch)
        s = load_settings()
        assert s.app_env == AppEnv.TEST
        assert s.livekit_url == "ws://localhost:7880"
        assert s.demo_mode is False

    def test_defaults_to_local_when_app_env_absent(self, monkeypatch: pytest.MonkeyPatch) -> None:
        _set_complete_env(monkeypatch)
        monkeypatch.delenv("APP_ENV")
        s = load_settings()
        assert s.app_env == AppEnv.LOCAL

    def test_raises_on_invalid_app_env(self, monkeypatch: pytest.MonkeyPatch) -> None:
        _set_complete_env(monkeypatch)
        monkeypatch.setenv("APP_ENV", "fantasy")
        with pytest.raises(SettingsError, match="fantasy"):
            load_settings()

    def test_raises_when_required_var_missing(self, monkeypatch: pytest.MonkeyPatch) -> None:
        _set_complete_env(monkeypatch)
        monkeypatch.delenv("OPENAI_API_KEY")
        with pytest.raises(SettingsError, match="OPENAI_API_KEY"):
            load_settings()

    def test_demo_mode_true_case_insensitive(self, monkeypatch: pytest.MonkeyPatch) -> None:
        _set_complete_env(monkeypatch)
        monkeypatch.setenv("DEMO_MODE", "True")
        s = load_settings()
        assert s.demo_mode is True

    def test_demo_mode_false_when_absent(self, monkeypatch: pytest.MonkeyPatch) -> None:
        _set_complete_env(monkeypatch)
        monkeypatch.delenv("DEMO_MODE", raising=False)
        s = load_settings()
        assert s.demo_mode is False

    def test_demo_mode_false_for_arbitrary_string(self, monkeypatch: pytest.MonkeyPatch) -> None:
        _set_complete_env(monkeypatch)
        monkeypatch.setenv("DEMO_MODE", "yes")
        s = load_settings()
        assert s.demo_mode is False


# ── Helpers ──────────────────────────────────────────────────────────


def _make_settings(app_env: AppEnv = AppEnv.TEST) -> Settings:
    return Settings(
        app_env=app_env,
        livekit_url="ws://localhost:7880",
        livekit_api_key="k",
        livekit_api_secret="s",
        deepgram_api_key="d",
        openai_api_key="o",
        elevenlabs_api_key="e",
        charger_api_url="http://localhost",
        charger_api_key="c",
        sip_trunk_production="tp",
        sip_trunk_staging="ts",
        sip_number="+1",
        supervisor_phone="+2",
        demo_mode=False,
    )


def _set_complete_env(mp: pytest.MonkeyPatch) -> None:
    env = {
        "APP_ENV": "test",
        "LIVEKIT_URL": "ws://localhost:7880",
        "LIVEKIT_API_KEY": "test-key",
        "LIVEKIT_API_SECRET": "test-secret",
        "DEEPGRAM_API_KEY": "test-deepgram",
        "OPENAI_API_KEY": "sk-test",
        "ELEVENLABS_API_KEY": "test-eleven",
        "CHARGER_API_URL": "http://localhost:8080",
        "CHARGER_API_KEY": "test-charger",
        "SIP_TRUNK_PRODUCTION": "trunk-prod",
        "SIP_TRUNK_STAGING": "trunk-staging",
        "SIP_NUMBER": "+10000000000",
        "SUPERVISOR_PHONE": "+10000000001",
        "DEMO_MODE": "false",
    }
    for k, v in env.items():
        mp.setenv(k, v)

"""Shared fixtures. Injected by pytest — do not import conftest directly."""
import pytest

from config.settings import Settings, AppEnv


@pytest.fixture()
def test_settings() -> Settings:
    """Fully-populated Settings with test-safe values."""
    return Settings(
        app_env=AppEnv.TEST,
        livekit_url="ws://localhost:7880",
        livekit_api_key="test-key",
        livekit_api_secret="test-secret",
        deepgram_api_key="test-deepgram",
        openai_api_key="sk-test",
        elevenlabs_api_key="test-eleven",
        charger_api_url="http://localhost:8080",
        charger_api_key="test-charger-key",
        sip_trunk_production="trunk-prod-alpha",
        sip_trunk_staging="trunk-staging",
        sip_number="+10000000000",
        supervisor_phone="+10000000001",
        demo_mode=False,
    )

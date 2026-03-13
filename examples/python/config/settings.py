"""
All environment access must go through this module.
Do not call os.environ or os.getenv directly elsewhere in the codebase.
"""
import os
from enum import Enum
from dataclasses import dataclass

from shared.errors import SettingsError


class AppEnv(str, Enum):
    LOCAL = "local"
    TEST = "test"
    STAGING = "staging"
    PRODUCTION = "production"


@dataclass(frozen=True)
class Settings:
    app_env: AppEnv

    # LiveKit
    livekit_url: str
    livekit_api_key: str
    livekit_api_secret: str

    # Voice pipeline providers
    deepgram_api_key: str
    openai_api_key: str
    elevenlabs_api_key: str

    # Charger status API
    charger_api_url: str
    charger_api_key: str

    # SIP / Telephony
    sip_trunk_production: str
    sip_trunk_staging: str
    sip_number: str
    supervisor_phone: str

    # Feature flags
    demo_mode: bool

    @property
    def is_production(self) -> bool:
        return self.app_env == AppEnv.PRODUCTION

    @property
    def is_test(self) -> bool:
        return self.app_env == AppEnv.TEST


def _require(key: str) -> str:
    """Return env var value or raise SettingsError if absent/blank."""
    value = os.getenv(key)
    if value is None or value.strip() == "":
        raise SettingsError(
            f"Required environment variable '{key}' is not set or is empty. "
            f"See .env.example for all required variables."
        )
    return value


def load_settings() -> Settings:
    """Read environment variables and return a validated Settings object."""
    raw_env = os.getenv("APP_ENV", "local")
    try:
        app_env = AppEnv(raw_env)
    except ValueError:
        valid = [e.value for e in AppEnv]
        raise SettingsError(
            f"APP_ENV='{raw_env}' is not valid. Must be one of: {valid}"
        ) from None

    return Settings(
        app_env=app_env,
        livekit_url=_require("LIVEKIT_URL"),
        livekit_api_key=_require("LIVEKIT_API_KEY"),
        livekit_api_secret=_require("LIVEKIT_API_SECRET"),
        deepgram_api_key=_require("DEEPGRAM_API_KEY"),
        openai_api_key=_require("OPENAI_API_KEY"),
        elevenlabs_api_key=_require("ELEVENLABS_API_KEY"),
        charger_api_url=_require("CHARGER_API_URL"),
        charger_api_key=_require("CHARGER_API_KEY"),
        sip_trunk_production=_require("SIP_TRUNK_PRODUCTION"),
        sip_trunk_staging=_require("SIP_TRUNK_STAGING"),
        sip_number=_require("SIP_NUMBER"),
        supervisor_phone=_require("SUPERVISOR_PHONE"),
        demo_mode=os.getenv("DEMO_MODE", "false").lower() == "true",
    )

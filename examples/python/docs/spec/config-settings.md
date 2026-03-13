# Spec: config/settings.py

## Purpose
Centralised environment access. The only module that reads environment variables directly.

## Exports

### AppEnv (Enum)
**Does:** Defines the four valid application environments.
**Values:** `local`, `test`, `staging`, `production`.
**Invariants:** Every value is a lowercase string. The enum is exhaustive — no other environments exist.

### Settings (dataclass, frozen)
**Does:** Holds all configuration values as typed, immutable fields.
**Accepts:** All fields via constructor.
**Invariants:** Once created, no field can be mutated (frozen dataclass).

#### Settings.is_production (property)
**Returns:** `True` if `app_env` is `AppEnv.PRODUCTION`, `False` otherwise.

#### Settings.is_test (property)
**Returns:** `True` if `app_env` is `AppEnv.TEST`, `False` otherwise.
**Invariants:** `is_production` and `is_test` are mutually exclusive. Both can be `False` (local, staging).

### _require(key: str) -> str
**Does:** Reads an environment variable and validates it is present and non-blank.
**Accepts:** `key` — the environment variable name (string).
**Returns:** The stripped value of the environment variable.
**Raises:** `SettingsError` with the variable name in the message when the variable is not set, is empty, or contains only whitespace.
**Invariants:** A return value of `"0"` is valid — the function must not treat falsy strings as absent.

### load_settings() -> Settings
**Does:** Reads all required environment variables and returns a populated Settings object.
**Returns:** A `Settings` instance with all fields populated.
**Raises:** `SettingsError` if `APP_ENV` is set to an invalid value. `SettingsError` (via `_require`) if any required variable is missing or blank.
**Invariants:** When `APP_ENV` is not set, defaults to `"local"`. `demo_mode` defaults to `False` when `DEMO_MODE` is absent. `demo_mode` is `True` only when `DEMO_MODE` is exactly `"true"` (case-insensitive).

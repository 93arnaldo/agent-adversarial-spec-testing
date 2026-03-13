# Spec: voice/routing.py

## Purpose
Determines which agent configuration to load for an inbound call based on SIP trunk ID, caller phone number, and feature flags. Pure logic — no I/O.

## Exports

### RouteResult (dataclass, frozen)
**Does:** Holds the resolved routing decision.
**Fields:**
- `scenario` (str): One of `"production"`, `"staging"`, `"demo"`.
- `prompt_key` (str): The key used to fetch the agent's system prompt.
- `operator_name` (str): The resolved operator identifier.
- `language` (str): BCP-47 language tag (e.g. `"en"`, `"en-IE"`, `"de"`).
- `escalation_enabled` (bool): Whether the agent can escalate to a human.

### TRUNK_OPERATORS (dict[str, str])
**Does:** Maps SIP trunk IDs to operator names.
**Known entries:**
- `"trunk-prod-alpha"` → `"alpha_charging"`
- `"trunk-prod-beta"` → `"beta_power"`
- `"trunk-staging"` → `"staging_test"`

### PHONE_PREFIX_OVERRIDES (dict[str, dict])
**Does:** Maps E.164 phone number prefixes to configuration overrides.
**Known entries:**
- `"+353"` → `{"language": "en-IE"}`
- `"+49"` → `{"language": "de"}`

### resolve_route(trunk_id, caller_phone=None, demo_mode=False) -> RouteResult
**Does:** Resolves the full routing configuration for an inbound call.
**Accepts:**
- `trunk_id` (str): The SIP trunk identifier. Required, must be non-empty.
- `caller_phone` (str | None): Caller's phone number in E.164 format. Optional.
- `demo_mode` (bool): If True, overrides scenario to `"demo"` and disables escalation.
**Returns:** A `RouteResult` with the resolved configuration.
**Raises:** `RoutingError` if `trunk_id` is empty, whitespace-only, or not found in `TRUNK_OPERATORS`.
**Invariants:**
- Return value is always a complete `RouteResult` — no `None` fields.
- `scenario` is always one of `"production"`, `"staging"`, `"demo"`.
- When `demo_mode=True`, `escalation_enabled` is always `False` regardless of operator defaults.
- Phone prefix overrides are applied after operator defaults and before demo mode override.
- Leading/trailing whitespace in `trunk_id` is stripped before lookup.
**Does not:** Make any network calls or read environment variables.

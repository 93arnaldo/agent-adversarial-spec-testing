"""
Call routing — determines which agent configuration to load based on
the inbound SIP trunk ID and caller phone number.

Pure logic module. No I/O, no external calls.
"""
from dataclasses import dataclass

from shared.errors import RoutingError


@dataclass(frozen=True)
class RouteResult:
    """The resolved routing decision for an inbound call."""

    scenario: str
    prompt_key: str
    operator_name: str
    language: str
    escalation_enabled: bool


# Trunk ID → operator mapping
TRUNK_OPERATORS: dict[str, str] = {
    "trunk-prod-alpha": "alpha_charging",
    "trunk-prod-beta": "beta_power",
    "trunk-staging": "staging_test",
}

# Operator → default configuration
OPERATOR_DEFAULTS: dict[str, dict] = {
    "alpha_charging": {
        "scenario": "production",
        "prompt_key": "alpha_support",
        "language": "en",
        "escalation_enabled": True,
    },
    "beta_power": {
        "scenario": "production",
        "prompt_key": "beta_support",
        "language": "en",
        "escalation_enabled": True,
    },
    "staging_test": {
        "scenario": "staging",
        "prompt_key": "staging_support",
        "language": "en",
        "escalation_enabled": False,
    },
}

# Phone number prefix overrides (e.g. Irish numbers get Irish English)
PHONE_PREFIX_OVERRIDES: dict[str, dict] = {
    "+353": {"language": "en-IE"},
    "+49": {"language": "de"},
}


def resolve_route(
    trunk_id: str,
    caller_phone: str | None = None,
    demo_mode: bool = False,
) -> RouteResult:
    """Determine the agent configuration for an inbound call.

    Args:
        trunk_id: The SIP trunk identifier from the inbound call.
        caller_phone: The caller's phone number in E.164 format. Optional.
        demo_mode: If True, override scenario to 'demo' with escalation disabled.

    Returns:
        A RouteResult with the resolved configuration.

    Raises:
        RoutingError: If trunk_id is empty or not recognised.
    """
    if not trunk_id or not trunk_id.strip():
        raise RoutingError("trunk_id must be a non-empty string")

    trunk_id = trunk_id.strip()

    operator = TRUNK_OPERATORS.get(trunk_id)
    if operator is None:
        raise RoutingError(
            f"Unknown trunk_id '{trunk_id}'. "
            f"Known trunks: {list(TRUNK_OPERATORS.keys())}"
        )

    defaults = OPERATOR_DEFAULTS[operator]

    scenario = defaults["scenario"]
    prompt_key = defaults["prompt_key"]
    language = defaults["language"]
    escalation_enabled = defaults["escalation_enabled"]

    # Phone prefix overrides
    if caller_phone:
        for prefix, overrides in PHONE_PREFIX_OVERRIDES.items():
            if caller_phone.startswith(prefix):
                language = overrides.get("language", language)
                break

    # Demo mode override
    if demo_mode:
        scenario = "demo"
        escalation_enabled = False

    return RouteResult(
        scenario=scenario,
        prompt_key=prompt_key,
        operator_name=operator,
        language=language,
        escalation_enabled=escalation_enabled,
    )

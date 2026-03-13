"""
Adversarial tests for voice/routing.py
Written from: docs/spec/voice-routing.md
"""
import pytest

from voice.routing import (
    PHONE_PREFIX_OVERRIDES,
    TRUNK_OPERATORS,
    RouteResult,
    resolve_route,
)
from shared.errors import RoutingError


class TestResolveRouteHappyPath:
    def test_known_trunk_returns_complete_route_result(self) -> None:
        result = resolve_route("trunk-prod-alpha")
        assert isinstance(result, RouteResult)
        assert result.scenario == "production"
        assert result.operator_name == "alpha_charging"
        assert result.prompt_key == "alpha_support"
        assert result.language == "en"
        assert result.escalation_enabled is True

    def test_each_known_trunk_resolves(self) -> None:
        for trunk_id in TRUNK_OPERATORS:
            result = resolve_route(trunk_id)
            assert result.scenario in ("production", "staging", "demo")
            assert result.operator_name != ""
            assert result.prompt_key != ""

    def test_staging_trunk_disables_escalation(self) -> None:
        result = resolve_route("trunk-staging")
        assert result.scenario == "staging"
        assert result.escalation_enabled is False


class TestResolveRouteInputValidation:
    def test_empty_string_raises(self) -> None:
        with pytest.raises(RoutingError, match="non-empty"):
            resolve_route("")

    def test_whitespace_only_raises(self) -> None:
        with pytest.raises(RoutingError, match="non-empty"):
            resolve_route("   ")

    def test_unknown_trunk_raises_with_trunk_id(self) -> None:
        with pytest.raises(RoutingError, match="unknown-trunk"):
            resolve_route("unknown-trunk")

    def test_unknown_trunk_error_lists_known_trunks(self) -> None:
        with pytest.raises(RoutingError, match="trunk-prod-alpha"):
            resolve_route("not-a-real-trunk")

    def test_whitespace_is_stripped_before_lookup(self) -> None:
        result = resolve_route("  trunk-prod-alpha  ")
        assert result.operator_name == "alpha_charging"


class TestPhonePrefixOverrides:
    def test_irish_number_gets_irish_language(self) -> None:
        result = resolve_route("trunk-prod-alpha", caller_phone="+353851234567")
        assert result.language == "en-IE"

    def test_german_number_gets_german_language(self) -> None:
        result = resolve_route("trunk-prod-alpha", caller_phone="+491701234567")
        assert result.language == "de"

    def test_uk_number_keeps_default_language(self) -> None:
        result = resolve_route("trunk-prod-alpha", caller_phone="+447911123456")
        assert result.language == "en"

    def test_none_phone_keeps_default_language(self) -> None:
        result = resolve_route("trunk-prod-alpha", caller_phone=None)
        assert result.language == "en"

    def test_empty_phone_keeps_default_language(self) -> None:
        result = resolve_route("trunk-prod-alpha", caller_phone="")
        assert result.language == "en"


class TestDemoMode:
    def test_demo_mode_overrides_scenario(self) -> None:
        result = resolve_route("trunk-prod-alpha", demo_mode=True)
        assert result.scenario == "demo"

    def test_demo_mode_disables_escalation(self) -> None:
        result = resolve_route("trunk-prod-alpha", demo_mode=True)
        assert result.escalation_enabled is False

    def test_demo_mode_preserves_operator_and_prompt(self) -> None:
        result = resolve_route("trunk-prod-alpha", demo_mode=True)
        assert result.operator_name == "alpha_charging"
        assert result.prompt_key == "alpha_support"

    def test_demo_mode_with_phone_override_applies_both(self) -> None:
        """Phone prefix overrides apply before demo mode override."""
        result = resolve_route("trunk-prod-alpha", caller_phone="+353851234567", demo_mode=True)
        assert result.language == "en-IE"
        assert result.scenario == "demo"
        assert result.escalation_enabled is False


class TestRouteResultInvariants:
    def test_no_none_fields_in_result(self) -> None:
        result = resolve_route("trunk-prod-alpha")
        assert result.scenario is not None
        assert result.prompt_key is not None
        assert result.operator_name is not None
        assert result.language is not None
        assert result.escalation_enabled is not None

    def test_result_is_frozen(self) -> None:
        result = resolve_route("trunk-prod-alpha")
        with pytest.raises(AttributeError, match="frozen"):
            result.scenario = "hacked"  # type: ignore[misc]

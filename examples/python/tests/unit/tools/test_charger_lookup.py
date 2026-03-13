"""
Adversarial tests for tools/charger_lookup.py
Written from: docs/spec/tools-charger-lookup.md
"""
import pytest
import httpx
import respx

from tools.charger_lookup import validate_evse_uid, get_charger_status
from shared.errors import ChargerLookupError

API_URL = "http://localhost:8080"
API_KEY = "test-key"
VALID_UID = "GB*ABC*E12345"


# ── validate_evse_uid ────────────────────────────────────────────────


class TestValidateEvseUid:
    def test_valid_uid(self) -> None:
        assert validate_evse_uid("GB*ABC*E12345") is True

    def test_valid_uid_long_operator(self) -> None:
        assert validate_evse_uid("DE*ABCDEF*E001") is True

    def test_case_insensitive(self) -> None:
        assert validate_evse_uid("gb*abc*e12345") is True

    def test_strips_whitespace(self) -> None:
        assert validate_evse_uid("  GB*ABC*E12345  ") is True

    def test_empty_string(self) -> None:
        assert validate_evse_uid("") is False

    def test_none_returns_false(self) -> None:
        assert validate_evse_uid(None) is False  # type: ignore[arg-type]

    def test_missing_country_code(self) -> None:
        assert validate_evse_uid("*ABC*E12345") is False

    def test_missing_e_prefix_on_station(self) -> None:
        assert validate_evse_uid("GB*ABC*12345") is False

    def test_wrong_separator(self) -> None:
        assert validate_evse_uid("GB-ABC-E12345") is False

    def test_too_short_operator(self) -> None:
        assert validate_evse_uid("GB*AB*E12345") is False

    def test_non_string_input(self) -> None:
        assert validate_evse_uid(12345) is False  # type: ignore[arg-type]


# ── get_charger_status ───────────────────────────────────────────────


class TestGetChargerStatusHappyPath:
    async def test_returns_four_keys_on_success(self) -> None:
        with respx.mock:
            respx.get(f"{API_URL}/chargers/{VALID_UID}").mock(
                return_value=httpx.Response(200, json=_valid_response())
            )
            result = await get_charger_status(VALID_UID, API_URL, API_KEY)

        assert set(result.keys()) == {"evse_uid", "status", "last_updated", "connector_type"}

    async def test_returns_only_required_keys(self) -> None:
        """Extra keys from API response must not leak through."""
        response_data = {**_valid_response(), "extra_field": "should_not_appear"}
        with respx.mock:
            respx.get(f"{API_URL}/chargers/{VALID_UID}").mock(
                return_value=httpx.Response(200, json=response_data)
            )
            result = await get_charger_status(VALID_UID, API_URL, API_KEY)

        assert "extra_field" not in result

    async def test_sends_bearer_auth_header(self) -> None:
        with respx.mock:
            route = respx.get(f"{API_URL}/chargers/{VALID_UID}").mock(
                return_value=httpx.Response(200, json=_valid_response())
            )
            await get_charger_status(VALID_UID, API_URL, API_KEY)

        assert route.calls[0].request.headers["Authorization"] == f"Bearer {API_KEY}"

    async def test_normalises_trailing_slash_on_api_url(self) -> None:
        with respx.mock:
            respx.get(f"{API_URL}/chargers/{VALID_UID}").mock(
                return_value=httpx.Response(200, json=_valid_response())
            )
            result = await get_charger_status(VALID_UID, f"{API_URL}/", API_KEY)

        assert result["evse_uid"] == VALID_UID


class TestGetChargerStatusInvalidInput:
    async def test_invalid_uid_raises_before_network_call(self) -> None:
        """No network call should be made if the UID is invalid."""
        with respx.mock:
            # If a request is made, respx will error — proving no call was made
            with pytest.raises(ChargerLookupError, match="Invalid EVSE UID"):
                await get_charger_status("bad-uid", API_URL, API_KEY)

    async def test_empty_uid_raises(self) -> None:
        with pytest.raises(ChargerLookupError, match="Invalid EVSE UID"):
            await get_charger_status("", API_URL, API_KEY)


class TestGetChargerStatusApiErrors:
    async def test_404_raises_not_found(self) -> None:
        with respx.mock:
            respx.get(f"{API_URL}/chargers/{VALID_UID}").mock(
                return_value=httpx.Response(404)
            )
            with pytest.raises(ChargerLookupError, match="not found"):
                await get_charger_status(VALID_UID, API_URL, API_KEY)

    async def test_500_raises_with_status_code(self) -> None:
        with respx.mock:
            respx.get(f"{API_URL}/chargers/{VALID_UID}").mock(
                return_value=httpx.Response(500)
            )
            with pytest.raises(ChargerLookupError, match="500"):
                await get_charger_status(VALID_UID, API_URL, API_KEY)

    async def test_timeout_raises(self) -> None:
        with respx.mock:
            respx.get(f"{API_URL}/chargers/{VALID_UID}").mock(
                side_effect=httpx.ReadTimeout("timed out")
            )
            with pytest.raises(ChargerLookupError, match="timed out"):
                await get_charger_status(VALID_UID, API_URL, API_KEY)

    async def test_network_error_raises(self) -> None:
        with respx.mock:
            respx.get(f"{API_URL}/chargers/{VALID_UID}").mock(
                side_effect=httpx.ConnectError("connection refused")
            )
            with pytest.raises(ChargerLookupError, match="request failed"):
                await get_charger_status(VALID_UID, API_URL, API_KEY)

    async def test_malformed_json_raises(self) -> None:
        with respx.mock:
            respx.get(f"{API_URL}/chargers/{VALID_UID}").mock(
                return_value=httpx.Response(200, content=b"not json")
            )
            with pytest.raises(ChargerLookupError, match="malformed JSON"):
                await get_charger_status(VALID_UID, API_URL, API_KEY)

    async def test_missing_required_key_raises(self) -> None:
        incomplete = {"evse_uid": VALID_UID, "status": "available"}
        with respx.mock:
            respx.get(f"{API_URL}/chargers/{VALID_UID}").mock(
                return_value=httpx.Response(200, json=incomplete)
            )
            with pytest.raises(ChargerLookupError, match="missing keys"):
                await get_charger_status(VALID_UID, API_URL, API_KEY)


# ── Helpers ──────────────────────────────────────────────────────────


def _valid_response() -> dict:
    return {
        "evse_uid": VALID_UID,
        "status": "available",
        "last_updated": "2026-03-11T12:00:00Z",
        "connector_type": "CCS2",
    }

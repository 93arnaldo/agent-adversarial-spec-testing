"""
Charger status lookup tool for the voice agent.

Queries an external API to retrieve charger status by EVSE UID.
Designed to be registered as a LiveKit function_tool.
"""
import logging
import re

import httpx

from shared.errors import ChargerLookupError

logger = logging.getLogger(__name__)

# EVSE UID pattern: 2-letter country code, asterisk, operator ID, asterisk,
# alphanumeric station ID. Example: GB*ABC*E12345
EVSE_UID_PATTERN = re.compile(r"^[A-Z]{2}\*[A-Z0-9]{3,6}\*E[A-Z0-9]{3,10}$")


def validate_evse_uid(uid: str) -> bool:
    """Check whether a string matches the EVSE UID format.

    Args:
        uid: The candidate EVSE UID string.

    Returns:
        True if the format is valid, False otherwise.
    """
    if not uid or not isinstance(uid, str):
        return False
    return bool(EVSE_UID_PATTERN.match(uid.strip().upper()))


async def get_charger_status(
    evse_uid: str,
    api_url: str,
    api_key: str,
    timeout: float = 5.0,
) -> dict:
    """Fetch the current status of a charger from the external API.

    Args:
        evse_uid: The EVSE UID to look up (e.g. 'GB*ABC*E12345').
        api_url: Base URL of the charger status API.
        api_key: API key for authentication.
        timeout: Request timeout in seconds. Defaults to 5.0.

    Returns:
        A dict with keys: evse_uid, status, last_updated, connector_type.

    Raises:
        ChargerLookupError: If the UID is invalid, the API returns an error,
            the response is malformed, or the request times out.
    """
    if not validate_evse_uid(evse_uid):
        raise ChargerLookupError(
            f"Invalid EVSE UID format: '{evse_uid}'. "
            f"Expected pattern: CC*OPR*EXXXXX (e.g. GB*ABC*E12345)"
        )

    evse_uid = evse_uid.strip().upper()
    url = f"{api_url.rstrip('/')}/chargers/{evse_uid}"

    logger.info(
        "Fetching charger status",
        extra={"evse_uid": evse_uid, "url": url},
    )

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                url,
                headers={"Authorization": f"Bearer {api_key}"},
                timeout=timeout,
            )
    except httpx.TimeoutException:
        logger.error("Charger API timeout", extra={"evse_uid": evse_uid})
        raise ChargerLookupError(
            f"Charger API timed out after {timeout}s for UID '{evse_uid}'"
        ) from None
    except httpx.RequestError as exc:
        logger.error(
            "Charger API request failed",
            extra={"evse_uid": evse_uid, "error": str(exc)},
        )
        raise ChargerLookupError(
            f"Charger API request failed for UID '{evse_uid}': {exc}"
        ) from exc

    if response.status_code == 404:
        raise ChargerLookupError(f"Charger not found: '{evse_uid}'")

    if response.status_code != 200:
        logger.error(
            "Charger API error response",
            extra={"evse_uid": evse_uid, "status": response.status_code},
        )
        raise ChargerLookupError(
            f"Charger API returned status {response.status_code} for '{evse_uid}'"
        )

    try:
        data = response.json()
    except Exception:
        raise ChargerLookupError(
            f"Charger API returned malformed JSON for '{evse_uid}'"
        ) from None

    required_keys = {"evse_uid", "status", "last_updated", "connector_type"}
    missing = required_keys - set(data.keys())
    if missing:
        raise ChargerLookupError(
            f"Charger API response missing keys: {missing} for '{evse_uid}'"
        )

    return {
        "evse_uid": data["evse_uid"],
        "status": data["status"],
        "last_updated": data["last_updated"],
        "connector_type": data["connector_type"],
    }

# Spec: tools/charger_lookup.py

## Purpose
Queries an external API to retrieve EV charger status by EVSE UID. Designed to be registered as a LiveKit function_tool.

## Exports

### EVSE_UID_PATTERN (re.Pattern)
**Does:** Compiled regex for validating EVSE UID format.
**Format:** `CC*OPR*EXXXXX` where CC is a 2-letter country code, OPR is 3–6 alphanumeric characters, and EXXXXX is 3–10 alphanumeric characters prefixed with `E`.
**Example valid UIDs:** `GB*ABC*E12345`, `DE*ABCDEF*E001`.

### validate_evse_uid(uid: str) -> bool
**Does:** Checks whether a string matches the EVSE UID format.
**Accepts:** `uid` — any string (or None).
**Returns:** `True` if the format is valid, `False` otherwise.
**Invariants:**
- Returns `False` for `None`, empty string, non-string inputs.
- Comparison is case-insensitive (input is uppercased before matching).
- Leading/trailing whitespace is stripped.
**Does not:** Make network calls or validate that the UID exists.

### get_charger_status(evse_uid, api_url, api_key, timeout=5.0) -> dict
**Does:** Fetches the current status of a charger from the external API.
**Accepts:**
- `evse_uid` (str): The EVSE UID to look up.
- `api_url` (str): Base URL of the charger status API.
- `api_key` (str): API key for Bearer token authentication.
- `timeout` (float): Request timeout in seconds. Defaults to 5.0.
**Returns:** A dict with keys: `evse_uid`, `status`, `last_updated`, `connector_type`.
**Raises:**
- `ChargerLookupError` if `evse_uid` fails validation (checked before any network call).
- `ChargerLookupError` if the API returns 404 (charger not found).
- `ChargerLookupError` if the API returns any non-200 status code.
- `ChargerLookupError` if the response body is not valid JSON.
- `ChargerLookupError` if the response JSON is missing any of the four required keys.
- `ChargerLookupError` if the request times out (wraps `httpx.TimeoutException`).
- `ChargerLookupError` if the request fails for any other network reason (wraps `httpx.RequestError`).
**Invariants:**
- Never makes a network call if the UID is invalid.
- The returned dict contains exactly the four required keys — no extra keys from the API response.
- The `Authorization` header uses the format `Bearer {api_key}`.
- The URL is constructed as `{api_url}/chargers/{evse_uid}` with trailing slashes on `api_url` normalised.

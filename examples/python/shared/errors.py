"""Base exception hierarchy. Leaf module — zero internal imports."""


class AgentError(Exception):
    """Base exception for all voice agent domain errors."""


class RoutingError(AgentError):
    """Raised when call routing cannot determine a scenario."""


class ChargerLookupError(AgentError):
    """Raised when the charger status API fails."""


class SettingsError(AgentError):
    """Raised when required configuration is missing or invalid."""

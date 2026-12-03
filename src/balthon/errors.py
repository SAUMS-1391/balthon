"""Exception hierarchy for Balthon."""

class BalthonError(Exception):
    """Base exception for all Balthon errors."""

class APIError(BalthonError):
    """Raised when the Bale API returns an unsuccessful response."""
    def __init__(self, description, error_code=None, payload=None):
        self.description = description
        self.error_code = error_code
        self.payload = payload
        super().__init__(description)

class NetworkError(BalthonError):
    """Network or HTTP transport failure."""

class InvalidTokenError(APIError):
    """The supplied bot token was rejected by Bale."""

class UpdateError(BalthonError):
    """An update could not be parsed or dispatched."""

class HandlerError(BalthonError):
    """A registered update handler failed."""

class FilterError(BalthonError):
    """A filter failed while evaluating an update."""

class StateError(BalthonError):
    """State manager operation failed."""

class AuthenticationError(InvalidTokenError):
    """Authentication failure returned by Bale."""

class RateLimitError(APIError):
    """Rate limit response; inspect retry_after in payload when present."""

class InvalidRequestError(APIError):
    """The request or one of its parameters was rejected."""

# Compatibility name used in the Balthon API design document.
BaleError = BalthonError
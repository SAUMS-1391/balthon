"""Exception hierarchy and readable error formatting for Balthon."""

import traceback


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


def format_error(title, exc, *, context=None, include_traceback=True):
    """Format an exception as a readable console report."""
    details = []

    if context:
        details.extend(
            f"{key}: {value}"
            for key, value in context.items()
            if value is not None
        )

    details.extend((
        f"Type: {type(exc).__name__}",
        f"Message: {str(exc) or '(no message)'}",
    ))

    if isinstance(exc, APIError):
        if exc.error_code is not None:
            details.append(f"API error code: {exc.error_code}")
        retry_after = (exc.payload or {}).get("parameters", {}).get("retry_after")
        if retry_after is not None:
            details.append(f"Retry after: {retry_after}s")

    frames = traceback.extract_tb(exc.__traceback__) if exc.__traceback__ else []
    if frames:
        frame = frames[-1]
        details.append(
            f"Location: {frame.filename}:{frame.lineno} in {frame.name}"
        )

    lines = [f"╭─ ❌ {title}"]
    lines.extend(f"│ {item}" for item in details)

    if include_traceback:
        trace = "".join(
            traceback.TracebackException.from_exception(exc).format(chain=True)
        ).rstrip()
        if trace:
            lines.append("│ Traceback:")
            lines.extend(
                f"│   {line}" if line else "│"
                for line in trace.splitlines()
            )

    lines.append("╰─")
    return "\n".join(lines)


# Compatibility name used in the Balthon API design document.
BaleError = BalthonError

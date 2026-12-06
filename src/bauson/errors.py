"""Exception hierarchy and readable error formatting for Balthon."""

import re
import traceback


_SECRET_PATTERNS = (
    re.compile(r'(?i)(/bot)[^/\s?]+'),
    re.compile(r'\b\d{5,}:[A-Za-z0-9_-]{10,}\b'),
)


def redact_secrets(value):
    """Redact bot tokens and token-bearing Bale API URL paths from text."""
    text = str(value)
    for index, pattern in enumerate(_SECRET_PATTERNS):
        replacement = r'\1[REDACTED]' if index == 0 else '[REDACTED]'
        text = pattern.sub(replacement, text)
    return text



class BalthonError(Exception):
    """Base exception for all Balthon errors."""


class APIError(BalthonError):
    """Raised when the Bale API returns an unsuccessful response."""

    def __init__(self, description, error_code=None, payload=None):
        self.description = redact_secrets(description)
        self.error_code = error_code
        self.payload = payload
        super().__init__(self.description)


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


class TimeoutError(BalthonError):
    """An input() operation did not receive a response before its timeout."""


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
            redact_secrets(f"{key}: {value}")
            for key, value in context.items()
            if value is not None
        )

    details.extend((
        f"Type: {type(exc).__name__}",
        f"Message: {redact_secrets(str(exc)) or '(no message)'}",
    ))

    if isinstance(exc, APIError):
        if exc.error_code is not None:
            details.append(f"API error code: {exc.error_code}")
        parameters = (exc.payload or {}).get("parameters") or {}
        retry_after = parameters.get("retry_after") if isinstance(parameters, dict) else None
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
        trace = redact_secrets("".join(
            traceback.TracebackException.from_exception(exc).format(chain=True)
        )).rstrip()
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

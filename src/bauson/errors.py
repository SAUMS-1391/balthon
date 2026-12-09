import os
import re
import traceback


_SECRET_PATTERNS = (
    re.compile(r'(?i)(/bot)[^/\s?]+'),
    re.compile(r'\b\d{5,}:[A-Za-z0-9_-]{10,}\b'),
)


def redact_secrets(value):
    text = str(value)
    for index, pattern in enumerate(_SECRET_PATTERNS):
        replacement = r'\1[REDACTED]' if index == 0 else '[REDACTED]'
        text = pattern.sub(replacement, text)
    return text



class BausonError(Exception):
    pass


class APIError(BausonError):
    def __init__(self, description, error_code=None, payload=None):
        self.description = redact_secrets(description)
        self.error_code = error_code
        self.payload = payload
        super().__init__(self.description)


class MediaError(BausonError):
    pass


class NetworkError(BausonError):
    pass


class InvalidTokenError(APIError):
    pass


class UpdateError(BausonError):
    pass


class HandlerError(BausonError):
    pass


class FilterError(BausonError):
    pass


class StateError(BausonError):
    pass


class TimeoutError(BausonError):
    pass


class AuthenticationError(InvalidTokenError):
    pass


class RateLimitError(APIError):
    pass


class InvalidRequestError(APIError):
    pass


def format_error(title, exc, *, context=None, include_traceback=True):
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
            f"Location: {os.path.basename(frame.filename)}:{frame.lineno} in {frame.name}"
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


BaleError = BausonError
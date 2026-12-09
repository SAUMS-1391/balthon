# Errors

This module defines Bauson's exception hierarchy and provides helpers for
removing sensitive information from error messages and formatting readable
console error reports.

All Bauson-specific exceptions inherit from `BausonError`, directly or
indirectly.

------------------------------------------------------------------------

# BausonError

Base exception for all errors raised by Bauson.

You can catch this exception to handle Bauson-specific errors generally.

### Example

```python
from bauson.errors import BausonError

try:
    # Run a Bauson operation.
    ...
except BausonError as error:
    print(error)
```

------------------------------------------------------------------------

# APIError

Raised when the Bale API returns an unsuccessful response.

Inherits from `BausonError`.

## Parameters

| Parameter | Required / Optional | Description |
|:--|:--|:--|
| `description` | Required | Error description returned by the API. |
| `error_code` | Optional | API error code, if available. |
| `payload` | Optional | Additional data returned with the API error. |

## Attributes

| Attribute | Description |
|:--|:--|
| `description` | Error description, with recognized bot-token secrets redacted. |
| `error_code` | API error code. |
| `payload` | Additional API error data. |

The exception message is set to the sanitized `description`.

### Example

```python
from bauson.errors import APIError

error = APIError(
    description="The request was rejected.",
    error_code=400
)

print(error.description)
print(error.error_code)
```

------------------------------------------------------------------------

# MediaError

Raised when media input supplied to a media operation is invalid or a
local media file cannot be opened.

Inherits from `BausonError`.

`send_media_group()` raises this exception for invalid group size, malformed
media items, unsupported `MediaType` values, invalid media values, invalid
`is_local_file` or `caption` values, and local file opening failures.

### Example

```python
from bauson.errors import MediaError

try:
    await bot.send_media_group(media=[])
except MediaError as error:
    print(error)
```

------------------------------------------------------------------------

# NetworkError

Represents a network or HTTP transport failure.

Inherits from `BausonError`.

Use this exception for failures that occur while communicating with the
Bale API, rather than for an unsuccessful API response.

------------------------------------------------------------------------

# InvalidTokenError

Raised when the supplied bot token is rejected by Bale.

Inherits from `APIError`.

------------------------------------------------------------------------

# UpdateError

Raised when an update cannot be parsed or dispatched.

Inherits from `BausonError`.

------------------------------------------------------------------------

# HandlerError

Represents a failure in a registered update handler.

Inherits from `BausonError`.

------------------------------------------------------------------------

# FilterError

Represents a failure while evaluating a filter.

Inherits from `BausonError`.

------------------------------------------------------------------------

# StateError

Represents a failure during a state manager operation.

Inherits from `BausonError`.

------------------------------------------------------------------------

# AuthenticationError

Represents an authentication failure returned by Bale.

Inherits from `InvalidTokenError`, and therefore also from `APIError` and
`BausonError`.

------------------------------------------------------------------------

# RateLimitError

Represents an API rate-limit response.

Inherits from `APIError`.

When the API provides a `retry_after` value in the error payload's
`parameters` object, `format_error()` includes that value in the report.

------------------------------------------------------------------------

# InvalidRequestError

Represents a request or request parameter rejected by the API.

Inherits from `APIError`.

------------------------------------------------------------------------

# redact_secrets

```python
redact_secrets(value)
```

Converts the supplied value to text and redacts recognized bot-token secrets.

It replaces:
- Token-bearing Bale API URL path segments, such as `/botTOKEN`, with
  `/bot[REDACTED]`.
- Text matching the bot-token pattern with `[REDACTED]`.

## Parameters

| Parameter | Required / Optional | Description |
|:--|:--|:--|
| `value` | Required | Value to convert to text and sanitize. |

## Returns

A string with recognized secrets redacted.

### Example

```python
from bauson.errors import redact_secrets

safe_text = redact_secrets("Request failed: /bot123456:secret")
print(safe_text)
```

------------------------------------------------------------------------

# format_error

```python
format_error(title, exc, *, context=None, include_traceback=True)
```

Formats an exception as a readable, multi-line console report.

The report includes the exception type and message. It can also include
additional context, the source location, API error details, and a traceback.

Recognized bot-token secrets are redacted from context values, exception
messages, and traceback text.

## Parameters

| Parameter | Required / Optional | Description |
|:--|:--|:--|
| `title` | Required | Title displayed at the top of the error report. |
| `exc` | Required | Exception to format. |
| `context` | Optional | Dictionary of additional context information. Entries whose values are `None` are skipped. |
| `include_traceback` | Optional | Whether to include the traceback. Defaults to `True`. |

## Returns

A formatted error report as a string.

## Additional information

For an `APIError`, the report also includes:
- The API error code, if available.
- The `retry_after` value, if it exists in `payload["parameters"]`.

If the exception has traceback information, the report includes the last
source location (filename, line number, and function name).

### Example

```python
from bauson.errors import APIError, format_error

try:
    raise APIError(
        description="The request was rejected.",
        error_code=400
    )
except APIError as error:
    report = format_error(
        "API Request Failed",
        error,
        context={"method": "send_message"}
    )
    print(report)
```

Set `include_traceback=False` to omit the traceback:

```python
report = format_error(
    "Operation Failed",
    error,
    include_traceback=False
)
```

------------------------------------------------------------------------

# TimeoutError

Raised when an operation exceeds its allowed waiting time.

Inherits from `BausonError`.

This exception is raised by `input()` when no matching response is received
before the configured timeout expires. If the timeout is set to `None`, the
operation waits indefinitely and does not raise `TimeoutError` because of a
timeout.

------------------------------------------------------------------------

# BaleError

Compatibility alias for `BausonError`.

`BaleError` and `BausonError` refer to the same exception class.

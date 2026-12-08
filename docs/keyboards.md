# Keyboards

The `bauson.keyboards` module contains the keyboard builder classes and related helpers. The six keyboard builder classes are `InLine`, `Keyboard`, `InLineButton`, `InLineRow`, `KeyboardButton`, and `KeyboardRow`.

Use `InLine` for buttons attached to a message and `Keyboard` for a reply keyboard displayed in the chat input area.

------------------------------------------------------------------------

# KeyboardButton

Creates a button for a reply keyboard.

## Parameters

| Parameter | Required / Optional | Description |
|:--|:--|:--|
| `text` | Required | Text displayed on the button. |
| `callback_data` | Optional | Accepted by the constructor for compatibility, but not serialized for a reply-keyboard button. Callback data belongs to inline keyboard buttons. |
| `attribute` | Optional | Additional button attributes. A dictionary is merged into the button data; another value is stored as `attribute`. |
| `request_contact` | Optional | Requests the user's contact. Defaults to `False`. |
| `request_location` | Optional | Requests the user's location. Defaults to `False`. |
| `url` | Optional | URL opened when the button is pressed. |
| `style` | Optional | Button style. |
| `disabled` | Optional | Disabled state. |
| `web_app` | Optional | Web app information. |
| `copy_text` | Optional | Copy-text information. |

### Example

```python
from bauson.keyboards import Keyboard, KeyboardButton, KeyboardRow

keyboard = Keyboard(
    KeyboardRow(
        KeyboardButton("Share contact", request_contact=True),
        KeyboardButton("Share location", request_location=True)
    )
)
```

------------------------------------------------------------------------

# InLineButton

Creates an inline keyboard button. It supports URL, callback data, copy text, web-app information, style, and disabled state. Its `to_dict()` output includes `callback_data` when supplied.

## Parameters

| Parameter | Required / Optional | Description |
|:--|:--|:--|
| `text` | Required | Text displayed on the button. |
| `url` | Optional | URL opened when the button is pressed. |
| `callback_data` | Optional | Data sent to the bot in a callback query. |
| `copy_text` | Optional | Copy-text information. |
| `web_app` | Optional | Web app information. |
| `style` | Optional | Button style. |
| `disabled` | Optional | Disabled state. |

## Class Attributes

| Attribute | Value | Meaning |
|:--|:--|:--|
| `InLineButton.Red` | `"danger"` | Danger-style button. |
| `InLineButton.Green` | `"success"` | Success-style button. |
| `InLineButton.Blue` | `"primary"` | Primary-style button. |

### Example

```python
from bauson.keyboards import InLine, InLineButton, InLineRow

keyboard = InLine(
    InLineRow(
        InLineButton("Open website", url="https://example.com"),
        InLineButton("Choose", callback_data="choose",
                     style=InLineButton.Green)
    )
)
```

------------------------------------------------------------------------

# InLineRow

Represents one row of inline keyboard buttons.

## Parameters

`*buttons` — one or more button objects or strings. A single list or tuple may also be passed. `KeyboardButton` instances are converted to `InLineButton` instances; strings become inline buttons.

------------------------------------------------------------------------

# KeyboardRow

Represents one row of reply keyboard buttons.

## Parameters

`*buttons` — one or more button objects or strings. A single list or tuple may also be passed. Strings are converted to `KeyboardButton` instances.

------------------------------------------------------------------------

# InLine

Creates an inline keyboard containing rows of buttons.

## Parameters

`*rows` — one or more `InLineRow` instances or iterables of button values. A single list or tuple may also be passed.

The resulting object converts to the Bale API structure using `to_dict()`.

------------------------------------------------------------------------

# Keyboard

Creates a reply keyboard containing rows of buttons.

## Parameters

| Parameter | Required / Optional | Default | Description |
|:--|:--|:--|:--|
| `*rows` | Required | — | One or more `KeyboardRow` instances or iterables of button values. A single list or tuple may also be passed. |
| `one_time` | Optional | `False` | Requests that the keyboard be hidden after use. |
| `resize` | Optional | `True` | Requests automatic keyboard resizing. |
| `selective` | Optional | `False` | Requests selective display of the keyboard. |

The resulting object converts to the Bale API structure using `to_dict()`.

### Example

```python
from bauson.keyboards import Keyboard, KeyboardButton, KeyboardRow

keyboard = Keyboard(
    KeyboardRow(
        KeyboardButton("Option 1"),
        KeyboardButton("Option 2")
    ),
    one_time=True,
    resize=True
)
```

------------------------------------------------------------------------

# InputFile

Represents a file input using a local path, an HTTP URL, or an existing Bale file ID.

## Class Methods

| Method | Description |
|:--|:--|
| `InputFile.path(value)` | Creates a file input from a local filesystem path. |
| `InputFile.url(value)` | Creates a file input from an HTTP URL. |
| `InputFile.id(value)` | Creates a file input from an existing Bale file ID. |

### Example

```python
from bauson.keyboards import InputFile

photo = InputFile.path("photo.jpg")
document = InputFile.url("https://example.com/document.pdf")
existing_file = InputFile.id("BALE_FILE_ID")
```

------------------------------------------------------------------------

# BotCommand

Represents a bot command definition.

## Parameters

| Parameter | Required / Optional | Description |
|:--|:--|:--|
| `command` | Required | Command name. |
| `description` | Required | User-facing command description. |

------------------------------------------------------------------------

# ReplyKeyboardRemove

Requests removal of the currently displayed reply keyboard.

## Parameters

| Parameter | Required / Optional | Default | Description |
|:--|:--|:--|:--|
| `selective` | Optional | `False` | Whether the removal request is selective. |

### Example

```python
from bauson.keyboards import ReplyKeyboardRemove

await bot.send_message("Keyboard removed.", markup=ReplyKeyboardRemove())
```

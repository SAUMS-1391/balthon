# Keyboards

This module provides classes for creating reply keyboards and inline
keyboards, defining bot commands, removing reply keyboards, and specifying
files for API operations.

------------------------------------------------------------------------

# KeyboardButton

A general-purpose keyboard button. Use it to define the button text and
configure actions such as sending callback data, opening a URL, or requesting
the user's contact or location.

## Parameters

| Parameter | Required / Optional | Description |
|:--|:--|:--|
| `text` | Required | Text displayed on the button. |
| `callback_data` | Optional | Data sent when the button is pressed. |
| `attribute` | Optional | Additional button attributes. |
| `request_contact` | Optional | Whether the button requests the user's contact. Defaults to `False`. |
| `request_location` | Optional | Whether the button requests the user's location. Defaults to `False`. |
| `url` | Optional | URL opened when the button is pressed. |
| `style` | Optional | Button style. |
| `disabled` | Optional | Disabled state. |
| `web_app` | Optional | Web app information associated with the button. |

### Example

```python
from balthon.keyboards import KeyboardButton, KeyBoard, KeyBoardRow

keyboard = KeyBoard(
    KeyBoardRow(
        KeyboardButton("Share contact", request_contact=True),
        KeyboardButton("Share location", request_location=True)
    )
)
```

------------------------------------------------------------------------

# InLineButton

An inline keyboard button with additional `style` and `disabled` options.

## Parameters

| Parameter | Required / Optional | Description |
|:--|:--|:--|
| `text` | Required | Text displayed on the button. |
| `url` | Optional | URL opened when the button is pressed. |
| `callback_data` | Optional | Data sent when the button is pressed. |
| `copy_text` | Optional | Text offered for copying. |
| `web_app` | Optional | Web app information associated with the button. |
| `style` | Optional | Button style. |
| `disabled` | Optional | Disabled state. |

## Class Attributes

| Attribute | Value | Description |
|:--|:--|:--|
| `Red` | `'danger'` | Red/danger style. |
| `Green` | `'success'` | Green/success style. |
| `Blue` | `'primary'` | Blue/primary style. |

### Example

```python
from balthon.keyboards import InLineButton, InLine

keyboard = InLine(
    [
        InLineButton("Open website", url="https://example.com"),
        InLineButton("Choose", callback_data="choose", style=InLineButton.Green)
    ]
)
```

------------------------------------------------------------------------

# InLineRow

Represents one row of inline keyboard buttons.

## Parameters

| Parameter | Required / Optional | Description |
|:--|:--|:--|
| `*buttons` | Required | Buttons included in the row. A list or tuple can also be passed as the single argument. |

You can pass `InLineButton` instances or other supported inline button
values.

------------------------------------------------------------------------

# KeyBoardRow

Represents one row of reply keyboard buttons.

## Parameters

| Parameter | Required / Optional | Description |
|:--|:--|:--|
| `*buttons` | Required | Buttons included in the row. A list or tuple can also be passed as the single argument. |

You can pass `KeyboardButton` instances, strings, or supported reply keyboard
button values.

------------------------------------------------------------------------

# InLine

Creates an inline keyboard containing rows of buttons.

## Parameters

| Parameter | Required / Optional | Description |
|:--|:--|:--|
| `*rows` | Required | Rows included in the keyboard. A list or tuple can also be passed as the single argument. |

Rows can be supplied as `InLineRow` instances or as iterables of buttons.

### Example

```python
from balthon.keyboards import InLine as InlineKeyboard
from balthon.keyboards import InLineButton, InLineRow

B1 = InLineButton("First", callback_data="first")
B2 = InLineButton("Second", callback_data="second")

R1 = InLineRow(B1, B2)
InLine = InlineKeyboard(R1)

await send_message('Click to your choose:', markup=InLine)
```

------------------------------------------------------------------------

# KeyBoard

Creates a reply keyboard containing rows of buttons.

## Parameters

| Parameter | Required / Optional | Description |
|:--|:--|:--|
| `*rows` | Required | Rows included in the keyboard. A list or tuple can also be passed as the single argument. |
| `one_time` | Optional | Whether the keyboard is intended to be hidden after use. Defaults to `False`. |
| `resize` | Optional | Whether the keyboard can be resized to fit the screen. Defaults to `True`. |

Rows can be supplied as `KeyBoardRow` instances or as iterables of buttons.

### Example

```python
from balthon.keyboards import KeyBoard, KeyBoardRow, KeyboardButton

keyboard = KeyBoard(
    KeyBoardRow(
        KeyboardButton("Option 1"),
        KeyboardButton("Option 2")
    ),
    one_time=True,
    resize=True
)
```

------------------------------------------------------------------------

# InputFile

Represents a file input using a local path, an HTTP URL, or an existing Bale
file ID.

Use one of its class methods to specify the type of file input.

## Class Methods

### path(value)

Creates an `InputFile` from a local filesystem path.

| Parameter | Required / Optional | Description |
|:--|:--|:--|
| `value` | Required | Local file path. |

### url(value)

Creates an `InputFile` from an HTTP URL.

| Parameter | Required / Optional | Description |
|:--|:--|:--|
| `value` | Required | File URL. |

### id(value)

Creates an `InputFile` from an existing Bale file ID.

| Parameter | Required / Optional | Description |
|:--|:--|:--|
| `value` | Required | Bale file ID. |

## Attributes

| Attribute | Description |
|:--|:--|
| `kind` | Input type: `'path'`, `'url'`, or `'id'`. |
| `value` | The supplied file value, stored as a string. |

### Example

```python
from balthon.keyboards import InputFile

local_file = InputFile.path("photo.jpg")
remote_file = InputFile.url("https://example.com/photo.jpg")
existing_file = InputFile.id("BAACAg...")

# Pass an InputFile instance to a file-upload method.
```

------------------------------------------------------------------------

# BotCommand

Represents a bot command with its command name and description.

## Parameters

| Parameter | Required / Optional | Description |
|:--|:--|:--|
| `command` | Required | Command name. |
| `description` | Required | Description displayed for the command. |

### Example

```python
from balthon.keyboards import BotCommand

command = BotCommand("start", "Start the bot")
```

------------------------------------------------------------------------

# ReplyKeyboardRemove

Removes the currently displayed reply keyboard.

## Parameters

| Parameter | Required / Optional | Description |
|:--|:--|:--|
| `selective` | Optional | Whether the removal applies selectively. Defaults to `False`. |

### Example

```python
from balthon.keyboards import ReplyKeyboardRemove

remove_keyboard = ReplyKeyboardRemove()
```

------------------------------------------------------------------------

# ReplyKeyboard

Creates a reply keyboard with support for selective display, resizing, and
one-time display options.

## Parameters

| Parameter | Required / Optional | Description |
|:--|:--|:--|
| `keyboard` | Required | Iterable containing the keyboard rows. |
| `resize_keyboard` | Optional | Whether the keyboard can be resized. Defaults to `True`. |
| `one_time_keyboard` | Optional | Whether the keyboard is intended to be hidden after use. Defaults to `False`. |
| `selective` | Optional | Whether the keyboard is shown selectively. Defaults to `False`. |

### Example

```python
from balthon.keyboards import ReplyKeyboard, KeyboardButton

keyboard = ReplyKeyboard(
    [[KeyboardButton("Yes"), KeyboardButton("No")]],
    resize_keyboard=True,
    one_time_keyboard=True
)
```

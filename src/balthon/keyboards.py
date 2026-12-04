
"""Keyboard, input-file and small API helper models."""

from pathlib import Path

from .models import (
    Button as _ReplyButton,
    KeypadRow,
    Keypad,
    InlineButton as _InlineButton,
    InlineRow as _InlineRow,
    InlineKeypad,
)


class KeyboardButton:
    """A general-purpose keyboard button."""

    __slots__ = (
        'text', 'callback_data', 'attribute',
        'request_contact', 'request_location',
        'url', 'style', 'disabled', 'web_app'
    )

    def __init__(
        self,
        text,
        callback_data=None,
        attribute=None,
        *,
        request_contact=False,
        request_location=False,
        url=None,
        style=None,
        disabled=None,
        web_app=None
    ):
        self.text = text
        self.callback_data = callback_data
        self.attribute = attribute
        self.request_contact = request_contact
        self.request_location = request_location
        self.url = url
        self.style = style
        self.disabled = disabled
        self.web_app = web_app

    def to_dict(self):
        result = {'text': self.text}

        if self.callback_data is not None:
            result['callback_data'] = self.callback_data

        if self.url is not None:
            result['url'] = self.url

        if self.request_contact:
            result['request_contact'] = True

        if self.request_location:
            result['request_location'] = True

        if self.web_app is not None:
            result['web_app'] = self.web_app

        if self.style is not None:
            result['style'] = self.style

        if self.disabled is not None:
            result['disabled'] = self.disabled

        if self.attribute is not None:
            if isinstance(self.attribute, dict):
                result.update(self.attribute)
            else:
                result['attribute'] = self.attribute

        return result


class InLineButton(_InlineButton):
    """An inline keyboard button with style and disabled options."""

    __slots__ = ('style', 'disabled')

    Red = 'danger'
    Green = 'success'
    Blue = 'primary'

    def __init__(
        self,
        text,
        url=None,
        callback_data=None,
        copy_text=None,
        web_app=None,
        style=None,
        disabled=None
    ):
        super().__init__(
            text,
            url=url,
            callback_data=callback_data,
            copy_text=copy_text,
            web_app=web_app
        )

        self.style = style
        self.disabled = disabled

    def to_dict(self):
        result = super().to_dict()

        if self.style is not None:
            result['style'] = self.style

        if self.disabled is not None:
            result['disabled'] = self.disabled

        return result


class InLineRow(_InlineRow):
    """A row of inline keyboard buttons."""

    def __init__(self, *buttons):
        if len(buttons) == 1 and isinstance(buttons[0], (list, tuple)):
            buttons = tuple(buttons[0])

        converted = []

        for button in buttons:
            if isinstance(button, _InlineButton):
                converted.append(button)

            elif isinstance(button, KeyboardButton):
                converted.append(
                    InLineButton(
                        button.text,
                        url=button.url,
                        callback_data=button.callback_data,
                        web_app=button.web_app,
                        style=button.style,
                        disabled=button.disabled
                    )
                )

            else:
                converted.append(button)

        super().__init__(converted)


class KeyBoardRow(KeypadRow):
    """A row of reply keyboard buttons."""

    def __init__(self, *buttons):
        if len(buttons) == 1 and isinstance(buttons[0], (list, tuple)):
            buttons = tuple(buttons[0])

        converted = []

        for button in buttons:
            if isinstance(button, (_ReplyButton, str)):
                converted.append(button)

            elif isinstance(button, KeyboardButton):
                converted.append(
                    _ReplyButton(
                        button.text,
                        request_contact=button.request_contact,
                        request_location=button.request_location
                    )
                )

            else:
                converted.append(button)

        super().__init__(converted)


class InLine(InlineKeypad):
    """An inline keyboard containing rows of buttons."""

    def __init__(self, *rows):
        if len(rows) == 1 and isinstance(rows[0], (list, tuple)):
            rows = tuple(rows[0])

        converted = [
            row if isinstance(row, _InlineRow) else InLineRow(*row)
            for row in rows
        ]

        super().__init__(converted)


class KeyBoard(Keypad):
    """A reply keyboard containing rows of buttons."""

    def __init__(self, *rows, one_time=False, resize=True):
        if len(rows) == 1 and isinstance(rows[0], (list, tuple)):
            rows = tuple(rows[0])

        converted = [
            row if isinstance(row, KeypadRow) else KeyBoardRow(*row)
            for row in rows
        ]

        super().__init__(
            converted,
            one_time=one_time,
            resize=resize
        )


class InputFile:
    """Represents a local path, HTTP URL, or existing Bale file ID."""

    __slots__ = ('kind', 'value')

    def __init__(self, kind, value):
        if kind not in {'path', 'url', 'id'}:
            raise ValueError(
                "InputFile kind must be 'path', 'url' or 'id'."
            )

        self.kind = kind
        self.value = str(value)

    @classmethod
    def path(cls, value):
        return cls('path', Path(value))

    @classmethod
    def url(cls, value):
        return cls('url', value)

    @classmethod
    def id(cls, value):
        return cls('id', value)

    def __str__(self):
        return str(self.value)


class BotCommand:
    __slots__ = ('command', 'description')

    def __init__(self, command, description):
        self.command = command
        self.description = description

    def to_dict(self):
        return {
            'command': self.command,
            'description': self.description
        }


class ReplyKeyboardRemove:
    __slots__ = ('remove_keyboard', 'selective')

    def __init__(self, selective=False):
        self.remove_keyboard = True
        self.selective = selective

    def to_dict(self):
        return {
            'remove_keyboard': True,
            'selective': self.selective
        }


class ReplyKeyboard(Keypad):
    __slots__ = ('selective',)

    def __init__(
        self,
        keyboard,
        resize_keyboard=True,
        one_time_keyboard=False,
        selective=False
    ):
        rows = [
            row if isinstance(row, KeypadRow) else KeyBoardRow(*row)
            for row in keyboard
        ]

        super().__init__(
            rows,
            one_time=one_time_keyboard,
            resize=resize_keyboard
        )

        self.selective = selective

    def to_dict(self):
        data = super().to_dict()

        if self.selective:
            data['selective'] = True

        return data

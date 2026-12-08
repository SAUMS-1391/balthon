from pathlib import Path
from typing import ClassVar


class KeyboardButton:
    __slots__ = (
        'text', 'callback_data', 'attribute', 'request_contact',
        'request_location', 'url', 'style', 'disabled', 'web_app',
        'copy_text'
    )

    def __init__(self, text, callback_data=None, attribute=None, *,
                 request_contact=False, request_location=False, url=None,
                 style=None, disabled=None, web_app=None, copy_text=None):
        self.text = text
        self.callback_data = callback_data
        self.attribute = attribute
        self.request_contact = request_contact
        self.request_location = request_location
        self.url = url
        self.style = style
        self.disabled = disabled
        self.web_app = web_app
        self.copy_text = copy_text

    def to_dict(self):
        result = {'text': self.text}
        for key in ('url', 'web_app', 'style', 'disabled'):
            value = getattr(self, key)
            if value is not None:
                result[key] = value
        if self.copy_text is not None:
            result['copy_text'] = (self.copy_text.to_dict()
                                   if hasattr(self.copy_text, 'to_dict')
                                   else self.copy_text)
        if self.request_contact:
            result['request_contact'] = True
        if self.request_location:
            result['request_location'] = True
        if self.attribute is not None:
            if isinstance(self.attribute, dict):
                result.update(self.attribute)
            else:
                result['attribute'] = self.attribute
        return result


class InLineButton(KeyboardButton):


    Red: ClassVar[str] = 'danger'
    Green: ClassVar[str] = 'success'
    Blue: ClassVar[str] = 'primary'

    def __init__(self, text, url=None, callback_data=None, copy_text=None,
                 web_app=None, style=None, disabled=None):
        super().__init__(
            text, callback_data=callback_data, url=url, copy_text=copy_text,
            web_app=web_app, style=style, disabled=disabled
        )

    def to_dict(self):
        result = super().to_dict()
        if self.callback_data is not None:
            result['callback_data'] = self.callback_data
        return result


class InLineRow:
    __slots__ = ('buttons',)

    def __init__(self, *buttons):
        if len(buttons) == 1 and isinstance(buttons[0], (list, tuple)):
            buttons = tuple(buttons[0])
        converted = []
        for button in buttons:
            if isinstance(button, InLineButton):
                converted.append(button)
            elif isinstance(button, KeyboardButton):
                converted.append(InLineButton(
                    button.text, url=button.url,
                    callback_data=button.callback_data,
                    copy_text=button.copy_text, web_app=button.web_app,
                    style=button.style, disabled=button.disabled
                ))
            elif isinstance(button, str):
                converted.append(InLineButton(button))
            else:
                converted.append(button)
        self.buttons = converted

    def to_list(self):
        result = []
        for button in self.buttons:
            if not hasattr(button, 'to_dict'):
                raise TypeError('InLineRow items must provide to_dict().')
            result.append(button.to_dict())
        return result


class KeyboardRow:
    __slots__ = ('buttons',)

    def __init__(self, *buttons):
        if len(buttons) == 1 and isinstance(buttons[0], (list, tuple)):
            buttons = tuple(buttons[0])
        self.buttons = [b if isinstance(b, KeyboardButton) else
                        KeyboardButton(b) if isinstance(b, str) else b
                        for b in buttons]

    def to_list(self):
        result = []
        for button in self.buttons:
            if not hasattr(button, 'to_dict'):
                raise TypeError('KeyboardRow items must provide to_dict().')
            result.append(button.to_dict())
        return result


class InLine:
    __slots__ = ('rows',)

    def __init__(self, *rows):
        if len(rows) == 1 and isinstance(rows[0], (list, tuple)):
            rows = tuple(rows[0])
        self.rows = [row if isinstance(row, InLineRow) else InLineRow(*row)
                     for row in rows]

    def to_dict(self):
        return {'inline_keyboard': [row.to_list() for row in self.rows]}

    def __str__(self):
        import json
        return json.dumps(self.to_dict(), ensure_ascii=False)


class Keyboard:
    __slots__ = ('rows', 'one_time_keyboard', 'resize_keyboard', 'selective')

    def __init__(self, *rows, one_time=False, resize=True, selective=False):
        if len(rows) == 1 and isinstance(rows[0], (list, tuple)):
            rows = tuple(rows[0])
        self.rows = [row if isinstance(row, KeyboardRow) else KeyboardRow(*row)
                     for row in rows]
        self.one_time_keyboard = one_time
        self.resize_keyboard = resize
        self.selective = selective

    def to_dict(self):
        result = {
            'keyboard': [row.to_list() for row in self.rows],
            'one_time_keyboard': self.one_time_keyboard,
            'resize_keyboard': self.resize_keyboard
        }
        if self.selective:
            result['selective'] = True
        return result

    def __str__(self):
        import json
        return json.dumps(self.to_dict(), ensure_ascii=False)


class InputFile:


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


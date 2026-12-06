import re
from typing import Union, Callable
from .models import Update
from .state import StateManager
import asyncio


def _is_valid_chat_reference(value):
    value = str(value)
    return bool(
        re.fullmatch(r'-?\d+', value)
        or (value.startswith('@') and len(value) > 1)
    )


class filters:
    __slots__ = ()

    @staticmethod
    def text(pattern=None) -> Callable:

        if pattern is None:

            return lambda message: message.text is not None

        elif isinstance(pattern, str):
            compiled = re.compile(pattern)
        else:
            compiled = pattern

        return lambda message: bool(message.text and compiled.search(message.text))

    @staticmethod
    def caption(pattern=None):

        if pattern is None:

            return lambda message: message.caption is not None

        elif isinstance(pattern, str):

            compiled = re.compile(pattern)

        else:
            compiled = pattern

        return lambda message: bool(message.caption and compiled.search(message.caption))

    @staticmethod
    def private() -> Callable:

        return lambda message: message.chat_type == 'private'

    @staticmethod
    def group():

        return lambda message: message.chat_type == 'group'

    @staticmethod
    def channel():

        return lambda message: message.chat_type == 'channel'

    @staticmethod
    def new_member():

        def _filter(update: Update):

            if update.new_chat_members is not None:
                return True

        return _filter

    @staticmethod
    def left_member():

        return lambda message: message.left_chat_member is not None

    @staticmethod
    def is_referral():

        def _filter(message):

            if message.text is None:
                return False

            parts = message.text.split(maxsplit=1)
            if not parts:
                return False
            command = parts[0].split('@', 1)[0]
            return command == '/start' and len(parts) == 2 and bool(parts[1].strip())
        return _filter

    @staticmethod
    def is_joined(*chat_ids: Union[str, int]):

        if not chat_ids:

            raise ValueError(
                "The 'is_joined' filter requires at least one chat ID.")

        for chat_id in chat_ids:
            if not _is_valid_chat_reference(chat_id):
                raise ValueError(
                    "is_joined filter error: chat_id must be a numeric ID or @username.")

        async def _filter(message: Update):

            bot = message._bot

            user_id = message.user_id
            if user_id is None:
                return False

            responses = await asyncio.gather(
                *(
                    bot.get_chat_member(user_id=user_id, chat_id=chat_id)
                    for chat_id in chat_ids
                )
            )

            return all(
                response.status in ('member', 'creator', 'administrator')
                or (
                    response.status == 'restricted'
                    and bool(getattr(response, 'is_member', False))
                )
                for response in responses
            )

        return _filter

    @staticmethod
    def not_is_joined(*chat_ids: Union[str, int]):

        if not chat_ids:
            raise ValueError(
                "The 'not_is_joined' filter requires at least one chat ID.")

        for chat_id in chat_ids:
            if not _is_valid_chat_reference(chat_id):
                raise ValueError(
                    "not_is_joined filter error: chat_id must be a numeric ID or @username.")

        async def _filter(message: Update):

            bot = message._bot

            user_id = message.user_id
            if user_id is None:
                return False

            responses = await asyncio.gather(
                *(
                    bot.get_chat_member(user_id=user_id, chat_id=chat_id)
                    for chat_id in chat_ids
                )
            )

            return all(
                response.status not in ('member', 'creator', 'administrator')
                and not (
                    response.status == 'restricted'
                    and bool(getattr(response, 'is_member', False))
                )
                for response in responses
            )

        return _filter

    @staticmethod
    def pre_checkout_query():

        def _filter(message: Update):

            if message.pre_checkout_query:

                return True

            return False

        return _filter

    @staticmethod
    def at_state(manager: StateManager, state: str = None):

        async def _filter(message: Update):

            if message.user_id:

                current_state = await manager.get_state_for(message)

                if state is None:
                    return current_state is not None

                return current_state == state

        return _filter

    @staticmethod
    def callback_query(button_data: str = None):

        def _filter(message: Update):

            if button_data is None:

                return message.callback_query is not None

            return message.callback_query is not None and message.callback_query.data == button_data

        return _filter

    @staticmethod
    def contact(phone_number: str = None):

        def _filter(message: Update):

            if phone_number is None:

                return message.contact is not None

            return message.contact is not None and message.contact.phone_number == phone_number

        return _filter

    @staticmethod
    def location():

        def _filter(message: Update):

            return message.location is not None
        return _filter

    @staticmethod
    def forward():

        def _filter(message: Update):

            return message.forward_date is not None
        return _filter

    @staticmethod
    def document():

        def _filter(message: Update):

            return message.document is not None
        return _filter

    @staticmethod
    def audio():
        return lambda update: update.audio is not None

    @staticmethod
    def regex(pattern):
        return filters.text(pattern)

    @staticmethod
    def photo():

        def _filter(message: Update):

            return message.photo is not None
        return _filter

    @staticmethod
    def reply():

        def _filter(message: Update):

            return message.reply_to_message is not None
        return _filter

    @staticmethod
    def voice():

        def _filter(message: Update):

            return message.voice is not None
        return _filter

    @staticmethod
    def animation():

        def _filter(message: Update):

            return message.animation is not None
        return _filter

    @staticmethod
    def video():

        def _filter(message: Update):

            return message.video is not None
        return _filter

    @staticmethod
    def sticker():

        def _filter(message: Update):

            return message.sticker is not None

        return _filter

    @staticmethod
    def successful_payment():

        def _filter(message: Update):

            return message.successful_payment is not None
        return _filter

    @staticmethod
    def invoice():

        def _filter(message: Update):

            return message.invoice is not None
        return _filter

    @staticmethod
    def entity():

        def _filter(message: Update):

            return message.entities is not None

        return _filter

    @staticmethod
    def equals(text: str):

        return lambda message: message.text == text

    @staticmethod
    def is_admin():

        async def _filter(update: Update):

            if update.chat_type == "private":
                return False

            bot = update._bot

            user_id = update.user_id

            if user_id is None:
                return False

            response = await bot.get_chat_member(
                user_id=user_id, chat_id=update.chat_id
            )

            return response.status == 'administrator'

        return _filter

    @staticmethod
    def is_member():

        async def _filter(update: Update):

            if update.chat_type == "private":
                return False

            bot = update._bot

            user_id = update.user_id

            if user_id is None:
                return False

            response = await bot.get_chat_member(
                user_id=user_id, chat_id=update.chat_id
            )

            return (
                response.status in ('member', 'administrator', 'creator')
                or (
                    response.status == 'restricted'
                    and bool(getattr(response, 'is_member', False))
                )
            )
        return _filter

    @staticmethod
    def is_creator():

        async def _filter(update: Update):

            if update.chat_type == "private":
                return False

            bot = update._bot

            user_id = update.user_id

            if user_id is None:
                return False

            response = await bot.get_chat_member(
                user_id=user_id, chat_id=update.chat_id
            )

            return response.status == 'creator'
        return _filter

    @staticmethod
    def is_restricted():

        async def _filter(update: Update):

            if update.chat_type == "private":
                return False

            bot = update._bot

            user_id = update.user_id

            if user_id is None:
                return False

            response = await bot.get_chat_member(
                user_id=user_id, chat_id=update.chat_id
            )

            return response.status == 'restricted'
        return _filter

    @staticmethod
    def user_id(id: Union[str, int]):

        if not str(id).isdigit():

            raise ValueError(
                "An error occurred in the user_id filter: ID must be numeric.")

        def _filter(update: Update):

            user_id = update.user_id

            if user_id is None:
                return False

            return int(id) == int(user_id)

        return _filter

    @staticmethod
    def chat_id(id: Union[str, int]):

        if not re.fullmatch(r'-?\d+', str(id)):
            raise ValueError(
                "An error occurred in the chat_id filter: ID must be numeric.")

        def _filter(update: Update):

            chat_id = update.chat_id

            if chat_id is None:
                return False

            return int(id) == int(chat_id)

        return _filter

    @staticmethod
    def command(command: str = None):

        if command is not None and command.startswith('/'):

            raise ValueError(
                "Invalid command format. Remove '/' from the beginning of the command name.")

        def _filter(update: Update):

            if update.text is None:
                return False

            text = str(update.text)

            parts = text.split(maxsplit=1)
            if not parts:
                return False

            received_command = parts[0].split('@', 1)[0]
            if command is None:
                return received_command.startswith('/')

            return received_command == f'/{command}'

        return _filter


# ---------------------------------------------------------------------------
# Logical filter expressions
# ---------------------------------------------------------------------------

import inspect as _inspect


class Filter:
    """
    Wrapper for sync/async filters.

    Supports:
        filter_a & filter_b   -> AND
        filter_a | filter_b   -> OR
        ~filter_a             -> NOT

    The result remains synchronous when all involved filters are synchronous.
    If at least one operand is asynchronous, the composed filter is async.
    """

    __slots__ = ("_func", "is_async")

    def __init__(self, func):
        if not callable(func):
            raise TypeError("Filter requires a callable.")
        self._func = func
        self.is_async = _inspect.iscoroutinefunction(func)

    def __call__(self, update):
        return self._func(update)

    @staticmethod
    async def _evaluate_async(filter_obj, update):
        result = filter_obj(update)
        if _inspect.isawaitable(result):
            result = await result
        return bool(result)

    def __and__(self, other):
        if not isinstance(other, Filter):
            return NotImplemented

        def combined(update):
            left = self(update)
            if _inspect.isawaitable(left):
                async def evaluate_left():
                    if not bool(await left):
                        return False
                    right = other(update)
                    if _inspect.isawaitable(right):
                        right = await right
                    return bool(right)
                return evaluate_left()

            if not bool(left):
                return False
            right = other(update)
            if _inspect.isawaitable(right):
                async def evaluate_right():
                    return bool(await right)
                return evaluate_right()
            return bool(right)

        result = Filter(combined)
        result.is_async = self.is_async or other.is_async
        return result

    def __or__(self, other):
        if not isinstance(other, Filter):
            return NotImplemented

        def combined(update):
            left = self(update)
            if _inspect.isawaitable(left):
                async def evaluate_left():
                    if bool(await left):
                        return True
                    right = other(update)
                    if _inspect.isawaitable(right):
                        right = await right
                    return bool(right)
                return evaluate_left()

            if bool(left):
                return True
            right = other(update)
            if _inspect.isawaitable(right):
                async def evaluate_right():
                    return bool(await right)
                return evaluate_right()
            return bool(right)

        result = Filter(combined)
        result.is_async = self.is_async or other.is_async
        return result

    def __invert__(self):
        def inverted(update):
            result = self(update)
            if _inspect.isawaitable(result):
                async def evaluate():
                    return not bool(await result)
                return evaluate()
            return not bool(result)

        result = Filter(inverted)
        result.is_async = self.is_async
        return result

    def __repr__(self):
        kind = "async" if self.is_async else "sync"
        return f"<Filter {kind}>"


# Convert every public filter factory above into a factory returning Filter.
# This keeps the individual filter implementations intact while making all
# of them composable through &, | and ~.
def _wrap_filter_factory(factory):
    def wrapped_factory(*args, **kwargs):
        result = factory(*args, **kwargs)
        if isinstance(result, Filter):
            return result
        return Filter(result)
    wrapped_factory.__name__ = getattr(factory, "__name__", "filter")
    wrapped_factory.__doc__ = getattr(factory, "__doc__", None)
    return wrapped_factory


for _filter_name, _filter_descriptor in tuple(vars(filters).items()):
    if isinstance(_filter_descriptor, staticmethod):
        setattr(
            filters,
            _filter_name,
            staticmethod(_wrap_filter_factory(_filter_descriptor.__func__))
        )

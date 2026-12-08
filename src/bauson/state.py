from time import monotonic
import math
import asyncio
from .models import Update


class StateManager:
    __slots__ = (
        'auto_clear',
        '_states',
        '_cleanup_task',
        '_cleanup_event',
        'lock'
    )

    def __init__(self, auto_clear: bool = True):
        self.auto_clear = auto_clear
        self._states = {}
        self._cleanup_task = None
        self._cleanup_event = asyncio.Event()
        self.lock = asyncio.Lock()

    async def set_state_for(self, update: Update, state, expire: int = 300):
        if (
            isinstance(expire, bool) or not isinstance(expire, (int, float))
            or not math.isfinite(expire) or expire <= 0
        ):
            raise ValueError("expire must be a finite number greater than 0.")
        if update.user_id is None:
            raise ValueError("Cannot store a state for an update without a user ID.")

        async with self.lock:
            self._states[(update.user_id, update.chat_id)] = {
                'state': state,
                'expires_at': monotonic() + expire
            }
            if self.auto_clear:
                self._cleanup_event.set()
            if self.auto_clear and (
                self._cleanup_task is None or self._cleanup_task.done()
            ):
                self._cleanup_task = asyncio.create_task(self._cleanup_loop())

    async def clear_state_for(self, update: Update):
        if update.user_id is None:
            return
        async with self.lock:
            self._states.pop((update.user_id, update.chat_id), None)
            if self.auto_clear:
                self._cleanup_event.set()

    async def get_state_for(self, update: Update):
        if update.user_id is None:
            return None
        async with self.lock:
            data = self._states.get((update.user_id, update.chat_id))
            if data is None:
                return None
            if monotonic() >= data['expires_at']:
                self._states.pop((update.user_id, update.chat_id), None)
                return None
            return data['state']

    async def close(self):

        task = self._cleanup_task
        if task is not None and not task.done():
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
        self._cleanup_task = None
        self._cleanup_event.set()

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        await self.close()

    async def _cleanup_loop(self):
        try:
            while True:
                async with self.lock:
                    now = monotonic()
                    expired = [
                        state_key for state_key, data in self._states.items()
                        if data['expires_at'] <= now
                    ]
                    for state_key in expired:
                        self._states.pop(state_key, None)

                    next_expiry = min(
                        (data['expires_at'] for data in self._states.values()),
                        default=None
                    )
                    self._cleanup_event.clear()
                    timeout = (
                        max(0.0, next_expiry - now)
                        if next_expiry is not None else None
                    )

                try:
                    if timeout is None:
                        await self._cleanup_event.wait()
                    else:
                        await asyncio.wait_for(
                            self._cleanup_event.wait(), timeout=timeout
                        )
                except asyncio.TimeoutError:
                    pass
        finally:
            if self._cleanup_task is asyncio.current_task():
                self._cleanup_task = None
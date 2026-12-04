from time import monotonic

import asyncio

from .models import Update





class StateManager:



    __slots__ = (

        'auto_clear',

        '_states',

        '_cleanup_task',

        'lock'

    )



    def __init__(self, auto_clear: bool = True):



        self.auto_clear = auto_clear

        self._states = {}

        self._cleanup_task = None

        self.lock = asyncio.Lock()



    async def set_state_for(self, update: Update, state, expire: int = 30):
        if expire <= 0:
            raise ValueError("expire must be greater than 0")
        if update.user_id is None:
            raise ValueError("Cannot store a state for an update without a user ID.")

        async with self.lock:
            self._states[update.user_id] = {
                'state': state,
                'expires_at': monotonic() + expire
            }
            if self.auto_clear and (
                self._cleanup_task is None or self._cleanup_task.done()
            ):
                self._cleanup_task = asyncio.create_task(self._cleanup_loop())

    async def clear_state_for(self, update: Update):
        if update.user_id is None:
            return
        async with self.lock:
            self._states.pop(update.user_id, None)

    async def get_state_for(self, update: Update):
        if update.user_id is None:
            return None
        async with self.lock:
            data = self._states.get(update.user_id)
            if data is None:
                return None
            if monotonic() >= data['expires_at']:
                if self.auto_clear:
                    self._states.pop(update.user_id, None)
                return None
            return data['state']

    async def close(self):
        """Cancel the automatic cleanup task and release its resources."""
        task = self._cleanup_task
        if task is not None and not task.done():
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
        self._cleanup_task = None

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
                        user_id for user_id, data in self._states.items()
                        if data['expires_at'] <= now
                    ]
                    for user_id in expired:
                        self._states.pop(user_id, None)
                await asyncio.sleep(20)
        finally:
            if self._cleanup_task is asyncio.current_task():
                self._cleanup_task = None

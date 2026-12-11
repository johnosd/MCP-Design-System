"""One async browser factory/lifetime; never shared across capture event loops."""
import asyncio

class BrowserSession:
    def __init__(self, factory):
        self.factory = factory
        self._task = None
        self._closed = False
        self._loop = None

    async def get(self):
        """Return the browser, starting the injected async factory at most once."""
        if self._closed:
            raise RuntimeError('Browser session is closed')
        loop = asyncio.get_running_loop()
        if self._loop is not None and self._loop is not loop:
            raise RuntimeError('Browser session belongs to a different event loop')
        self._loop = loop
        if self._task is None:
            self._task = loop.create_task(self.factory())
        return await asyncio.shield(self._task)

    async def close(self):
        """Close once and reject later reuse. Contexts remain caller-owned."""
        if self._closed:
            return
        self._closed = True
        if self._task is None:
            return
        if not self._task.done():
            self._task.cancel()
        try:
            browser = await self._task
        except (asyncio.CancelledError, Exception):
            return
        await browser.close()

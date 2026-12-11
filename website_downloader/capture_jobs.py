"""Bounded capture admission. Storage, browser and HTTP stay outside this module."""
import threading

class CaptureScheduler:
    def __init__(self, capacity=2):
        if type(capacity) is not int or capacity < 1:
            raise ValueError('capacity deve ser inteiro positivo')
        self.capacity = capacity
        self._condition = threading.Condition()
        self._running = 0
        self._waiting = 0

    def run(self, operation, *, on_state=None):
        """Run one operation in a bounded slot; callback receives queued/running."""
        if not callable(operation):
            raise TypeError('operation deve ser executável')
        entered = False
        with self._condition:
            self._waiting += 1
        try:
            if on_state:
                on_state('queued')
            with self._condition:
                while self._running >= self.capacity:
                    self._condition.wait()
                self._waiting -= 1
                self._running += 1
                entered = True
            if on_state:
                on_state('running')
            return operation()
        finally:
            with self._condition:
                if entered:
                    self._running -= 1
                else:
                    self._waiting -= 1
                self._condition.notify_all()

    def status(self):
        """Return capacity, running and waiting without exposing job data."""
        with self._condition:
            return {'capacity':self.capacity,'running':self._running,'waiting':self._waiting}

import time
import threading
from pynput import keyboard

class ActivityMonitor:
    def __init__(self):
        self.key_count = 0
        self.last_activity_time = time.time()
        self.lock = threading.Lock()
        self._listener = None
        self.is_running = False

    def start(self):
        if self.is_running:
            return
        self.is_running = True
        self._listener = keyboard.Listener(on_press=self._on_press)
        self._listener.start()

    def stop(self):
        if not self.is_running:
            return
        self.is_running = False
        if self._listener:
            self._listener.stop()
            self._listener = None

    def _on_press(self, key):
        with self.lock:
            self.key_count += 1
            self.last_activity_time = time.time()

    def get_and_reset_count(self) -> int:
        """Returns the key count since last call and resets it."""
        with self.lock:
            count = self.key_count
            self.key_count = 0
            return count

    def get_time_since_last_activity(self) -> float:
        """Returns seconds since the last key press."""
        with self.lock:
            return time.time() - self.last_activity_time

monitor = ActivityMonitor()

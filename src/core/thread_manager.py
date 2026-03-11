"""Thread manager for tracking and joining background command threads."""
import threading


class ThreadManager:
    """Tracks spawned threads for command execution and ensures clean shutdown."""

    def __init__(self):
        self.threads = set()
        self.lock = threading.Lock()

    def add_thread(self, thread: threading.Thread) -> None:
        """Add a thread to the managed set.

        Args:
            thread: The thread to track.
        """
        with self.lock:
            self.threads.add(thread)

    def join_all_threads(self) -> None:
        """Join all tracked threads and clear the set."""
        with self.lock:
            for thread in self.threads:
                try:
                    thread.join()
                except Exception as e:
                    print(f"Error joining thread: {e}")
            self.threads.clear()

"""Singleton notice queue for task-completion notifications from the process pool."""
from queue import Queue


class NoticeQueue:
    """Singleton queue that receives (image_id, task_id) tuples from pool callbacks."""

    _instance = None
    notice_queue = Queue()

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(NoticeQueue, cls).__new__(cls)
        return cls._instance

    @staticmethod
    def getInstance():
        if NoticeQueue._instance is None:
            NoticeQueue._instance = NoticeQueue()
        return NoticeQueue._instance

    def add_queue(self, image_id: int) -> None:
        """Put a notification tuple onto the queue.

        Args:
            image_id: A (image_id, task_id) tuple, or (None, None) as sentinel.
        """
        self.notice_queue.put(image_id)

    def get_notice(self):
        """Block until a notification is available and return it.

        Returns:
            A (image_id, task_id) tuple, or -1 if an unexpected error occurs.
        """
        try:
            notice = self.notice_queue.get()
            return notice
        except:
            # If the queue is empty and `get()` raises an exception,
            return -1

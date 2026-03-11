"""Singleton registry managing image and task collections with thread-safe access."""
from queue import Queue
from threading import Lock


class Registry:
    """Thread-safe singleton registry for images, tasks, and the output queue."""

    _instance = None
    image_lock = None  # Lock for image-related operations
    task_lock = None  # Lock for task-related operations

    def __init__(self):
        if not hasattr(self, "initialized"):
            self.task_registry = []
            self.image_registry = []
            self.task_lock = Lock()
            self.image_lock = Lock()
            self.output_queue = Queue()
            self.initialized = True

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Registry, cls).__new__(cls)
        return cls._instance

    @staticmethod
    def getInstance():
        if Registry._instance is None:
            Registry._instance = Registry()
        return Registry._instance

    @classmethod
    def _reset(cls) -> None:
        """Reset the singleton for testing.  Clears all registries and the output queue."""
        cls._instance = None

    def get_last_task_id(self) -> int:
        """Return the next available task ID (equal to the current task count).

        Returns:
            int: The ID to assign to the next task.
        """
        with self.task_lock:
            return len(self.task_registry)

    def get_last_image_id(self) -> int:
        """Return the next available image ID (equal to the current image count).

        Returns:
            int: The ID to assign to the next image.
        """
        with self.image_lock:
            return len(self.image_registry)

    def add_task(self, task) -> None:
        """Append a task to the task registry.

        Args:
            task: The Task object to register.
        """
        with self.task_lock:
            self.task_registry.append(task)

    def add_image(self, image) -> None:
        """Append an image description to the image registry.

        Args:
            image: The ImageDescription object to register.
        """
        with self.image_lock:
            self.image_registry.append(image)

    def remove_image(self, image) -> None:
        """Remove an image description from the image registry.

        Args:
            image: The ImageDescription object to remove.
        """
        with self.image_lock:
            self.image_registry.remove(image)

    def remove_task(self, task) -> None:
        """Remove a task from the task registry.

        Args:
            task: The Task object to remove.
        """
        with self.task_lock:
            self.task_registry.remove(task)

    def get_image_desc_by_id(self, image_id: int):
        """Return the ImageDescription with the given ID, or None if not found.

        Args:
            image_id (int): The image ID to look up.

        Returns:
            ImageDescription | None: The matching description, or None.
        """
        with self.image_lock:
            for image in self.image_registry:
                if image.image_id == image_id:
                    return image

    def get_task_by_id(self, task_id: int):
        """Return the Task with the given ID, or None if not found.

        Args:
            task_id (int): The task ID to look up.

        Returns:
            Task | None: The matching task, or None.
        """
        with self.task_lock:
            for task in self.task_registry:
                if task.task_id == task_id:
                    return task

    def add_to_output_queue(self, output_str: str) -> None:
        """Put a string onto the output queue for display by the output thread.

        Args:
            output_str (str): The string to enqueue.
        """
        self.output_queue.put(output_str)

    def get_tasks_working_on_image(self, image_id: int) -> list:
        """Return all tasks whose input or output image matches the given ID.

        Args:
            image_id (int): The image ID to search for.

        Returns:
            list: Tasks referencing this image as input or output.
        """
        tasks = []
        with self.task_lock:
            for task in self.task_registry:
                if task.image_id == image_id or task.output_id == image_id:
                    tasks.append(task)

            return tasks

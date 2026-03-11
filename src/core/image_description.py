"""ImageDescription data class holding metadata and synchronization state for a single image."""
import cv2
import numpy as np

from src.core.status import Status
import threading


def get_image_size(image_npy_array):
    """
    Gets the size of an image.

    Args:
        image_npy_array (np.array | str): The numpy array representation of the image or its file path.
    """
    if isinstance(image_npy_array, np.ndarray):
        return image_npy_array.shape[0], image_npy_array.shape[1]  # Height and width
    elif isinstance(image_npy_array, str):
        img = cv2.imread(image_npy_array)  # cv2.imread returns Np array with pixels, with 3 dimensions (h, w, number of channels)
        return img.shape[:2]


class ImageDescription:
    def __init__(self, image_path: str = '', image_id: int = 0, task_id: int = None, task_list: list = None, image_size_before: tuple = None, image_size_after: tuple = None, types_of_applied_filters: list = None, status: Status = Status.PROCESSING):
        self.image_id = image_id
        self.image_path = image_path
        self.task_id = task_id
        self.task_list = task_list if task_list else []
        self.image_size_before = image_size_before
        self.image_size_after = image_size_after
        self.processing_time = 0
        self.types_of_applied_filters = types_of_applied_filters if types_of_applied_filters else []
        self.status = status
        self.condition = threading.Condition()  # Condition for signaling status changes

    def mark_as_available(self) -> None:
        """Set status to AVAILABLE and notify all waiting threads."""
        with self.condition:  # Acquire the condition lock
            self.status = Status.AVAILABLE
            self.condition.notify_all()  # Notify all threads waiting on this condition

    def schedule_for_deletion(self) -> None:
        """Set status to SCHEDULED (for deletion) and notify all waiting threads."""
        with self.condition:  # Acquire the condition lock
            self.status = Status.SCHEDULED
            self.condition.notify_all()  # Notify all threads waiting on this condition

    def __str__(self) -> str:
        image_info = f"Path: {self.image_path}, ID: {self.image_id}"

        task_info = "No associated tasks"
        if self.task_id is not None:
            task_info = f"Task ID: {self.task_id}, Tasks: {len(self.task_list)}"

        image_size_before = "(unknown)"
        if self.image_size_before is not None:
            height, width = self.image_size_before
            image_size_before = f"Size before processing: Height={height}, Width={width}"

        image_size_after = "(unknown)"
        if self.image_size_after is not None:
            height, width = self.image_size_after
            image_size_after = f"Size after processing: Height={height}, Width={width}"

        filters = "None"
        if self.types_of_applied_filters:
            filters = ', '.join(self.types_of_applied_filters)

        tasks_str = ", \n ".join(str(task) for task in self.task_list)

        return f"{image_info}\n{task_info}\nImage Size:\n  Before: {image_size_before}\n  After: {image_size_after}\nApplied Filters: {filters}\nTasks: {tasks_str}"

    def set_size_before(self) -> None:
        """Read the image from disk and store its dimensions as image_size_before."""
        image_npy_array = cv2.imread(self.image_path)
        self.image_size_before = get_image_size(image_npy_array)

    def set_size_after(self) -> None:
        """Read the image from disk and store its dimensions as image_size_after."""
        image_npy_array = cv2.imread(self.image_path)
        self.image_size_after = get_image_size(image_npy_array)

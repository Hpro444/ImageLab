"""Task class representing a single image transformation job with full lifecycle management."""
import datetime
import threading
from multiprocessing import Pool

from src.core.notice_queue import NoticeQueue
from src.core.status import Status
from src.transformations.transformation_factory import TransformationFactory


class Task:
    def __init__(self, task_id, image_id, transformation_type, output_id: int = 0, status: Status = Status.WAITING, parameters=None, start_time=None, end_time=None, output_location=None):
        """
        Initializes a Task object.

        Args:
            task_id (int): Unique identifier for the task.
            image_id (int): ID of the image this task is operating on.
            transformation_type (str): Type of transformation being applied.
            output_id (int): Unique identifier for the output image of this task.
            status (str): Status of the task (waiting, in progress, completed, failed).
            parameters (dict): Additional parameters for the transformation (optional).
            start_time (str): Timestamp for when the task started (optional).
            end_time (str): Timestamp for when the task completed (optional).
            output_location (str): File path to the output image (optional).
        """
        self.task_id = task_id
        self.image_id = image_id
        self.transformation_type = transformation_type
        self.output_id = output_id
        self.status = status
        self.parameters = parameters if parameters else {}
        self.start_time = start_time
        self.end_time = end_time
        self.output_location = output_location
        self.condition = threading.Condition()

    def __str__(self):
        return f"Task ID: {self.task_id}, Image ID: {self.image_id}, Type: {self.transformation_type}, Status: {self.status}"

    def start_task(self, start_time) -> None:
        """Mark the task as PROCESSING and record the start time.

        Args:
            start_time: A datetime timestamp for when processing began.
        """
        self.start_time = start_time
        self.status = Status.PROCESSING

    def end_task(self) -> None:
        """Mark the task as PROCESSED, record end time, and notify waiting threads."""
        self.end_time = datetime.datetime.now()
        with self.condition:
            self.status = Status.PROCESSED
            self.condition.notify_all()

    def complete_task(self) -> None:
        """Put a completion notice onto the NoticeQueue so the main thread can react."""
        noticeQueue = NoticeQueue.getInstance()
        noticeQueue.add_queue((self.output_id, self.task_id))

    def callback_wrapper(self, _) -> None:
        """Pool callback that delegates to complete_task.

        Args:
            _: The return value from the pool worker (ignored).
        """
        self.complete_task()

    def process(self, pool: Pool) -> None:
        """Submit this task to the multiprocessing pool for asynchronous execution.

        Args:
            pool (Pool): The active multiprocessing pool.
        """
        self.start_task(start_time=datetime.datetime.now())
        fun = TransformationFactory.return_function(self.transformation_type)
        args = TransformationFactory.format_argument(self.transformation_type, self.output_location, self.image_id, self.parameters)
        pool.apply_async(fun, args, callback=self.callback_wrapper)

    def set_status_cancelled(self) -> None:
        """Mark the task as CANCELLED and notify waiting threads."""
        with self.condition:
            self.status = Status.CANCELLED
            self.condition.notify_all()

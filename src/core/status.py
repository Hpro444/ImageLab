"""Status enum defining all possible lifecycle states for images and tasks."""
from enum import Enum


class Status(Enum):
    """
    Statuses of an image in the system.
    """

    SCHEDULED = "Scheduled for deletion"
    AVAILABLE = "Available for processing"
    PROCESSING = "Being processed"
    PROCESSED = "Processed successfully"
    FAILED = "Processing failed"
    WAITING = "Waiting for processing"
    CANCELLED = "Processing cancelled"

    def __str__(self):
        return self.value

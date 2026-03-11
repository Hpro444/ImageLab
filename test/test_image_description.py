"""Tests for ImageDescription and get_image_size."""
import os
import unittest

import cv2
import numpy as np

from src.core.image_description import ImageDescription, get_image_size
from src.core.status import Status


RESOURCES = os.path.join(os.path.dirname(__file__), '..', 'resources')
IMAGE_PATH = os.path.join(RESOURCES, 'image_test1.jpg')


class TestGetImageSize(unittest.TestCase):

    def test_numpy_array(self):
        arr = np.zeros((20, 30, 3), dtype=np.uint8)
        h, w = get_image_size(arr)
        self.assertEqual(h, 20)
        self.assertEqual(w, 30)

    def test_file_path(self):
        img = cv2.imread(IMAGE_PATH)
        expected_h, expected_w = img.shape[:2]
        h, w = get_image_size(IMAGE_PATH)
        self.assertEqual(h, expected_h)
        self.assertEqual(w, expected_w)


class TestImageDescription(unittest.TestCase):

    def _make(self, **kwargs):
        return ImageDescription(image_path='dummy.jpg', image_id=0, **kwargs)

    def test_default_status_is_processing(self):
        desc = self._make()
        self.assertEqual(desc.status, Status.PROCESSING)

    def test_mark_as_available_sets_status(self):
        desc = self._make()
        desc.mark_as_available()
        self.assertEqual(desc.status, Status.AVAILABLE)

    def test_schedule_for_deletion_sets_status(self):
        desc = self._make()
        desc.schedule_for_deletion()
        self.assertEqual(desc.status, Status.SCHEDULED)

    def test_mark_as_available_notifies_waiting_thread(self):
        """A thread waiting on the condition is unblocked when mark_as_available fires."""
        import threading
        desc = self._make()
        notified = threading.Event()

        def waiter():
            with desc.condition:
                desc.condition.wait_for(lambda: desc.status == Status.AVAILABLE, timeout=2)
                notified.set()

        t = threading.Thread(target=waiter)
        t.start()
        desc.mark_as_available()
        t.join(timeout=2)
        self.assertTrue(notified.is_set())

    def test_task_list_defaults_to_empty(self):
        desc = self._make()
        self.assertEqual(desc.task_list, [])

    def test_types_of_applied_filters_defaults_to_empty(self):
        desc = self._make()
        self.assertEqual(desc.types_of_applied_filters, [])

    def test_str_contains_path_and_id(self):
        desc = ImageDescription(image_path='my_image.jpg', image_id=42)
        s = str(desc)
        self.assertIn('my_image.jpg', s)
        self.assertIn('42', s)

    def test_str_shows_filters(self):
        desc = self._make(types_of_applied_filters=['gaussianBlurImage', 'grayscale'])
        s = str(desc)
        self.assertIn('gaussianBlurImage', s)
        self.assertIn('grayscale', s)

    def test_set_size_before(self):
        desc = ImageDescription(image_path=IMAGE_PATH, image_id=0)
        desc.set_size_before()
        self.assertIsNotNone(desc.image_size_before)
        self.assertEqual(len(desc.image_size_before), 2)

    def test_set_size_after(self):
        desc = ImageDescription(image_path=IMAGE_PATH, image_id=0)
        desc.set_size_after()
        self.assertIsNotNone(desc.image_size_after)
        self.assertEqual(len(desc.image_size_after), 2)

    def test_size_before_and_after_match_for_same_image(self):
        desc = ImageDescription(image_path=IMAGE_PATH, image_id=0)
        desc.set_size_before()
        desc.set_size_after()
        self.assertEqual(desc.image_size_before, desc.image_size_after)


if __name__ == '__main__':
    unittest.main()

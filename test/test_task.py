"""Tests for Task lifecycle: status transitions, timing, queue integration."""
import datetime
import threading
import unittest

from src.core.notice_queue import NoticeQueue
from src.core.status import Status
from src.core.task import Task


def _drain_notice_queue():
    nq = NoticeQueue.getInstance()
    while not nq.notice_queue.empty():
        nq.notice_queue.get_nowait()


class TestTask(unittest.TestCase):

    def setUp(self):
        _drain_notice_queue()

    def tearDown(self):
        _drain_notice_queue()

    def _make(self, **kwargs):
        return Task(task_id=0, image_id=0, transformation_type='gaussianBlurImage', **kwargs)

    def test_default_status_is_waiting(self):
        task = self._make()
        self.assertEqual(task.status, Status.WAITING)

    def test_start_task_sets_processing(self):
        task = self._make()
        t = datetime.datetime.now()
        task.start_task(t)
        self.assertEqual(task.status, Status.PROCESSING)
        self.assertEqual(task.start_time, t)

    def test_end_task_sets_processed(self):
        task = self._make()
        task.start_task(datetime.datetime.now())
        task.end_task()
        self.assertEqual(task.status, Status.PROCESSED)
        self.assertIsNotNone(task.end_time)

    def test_end_task_notifies_waiting_thread(self):
        task = self._make()
        task.start_task(datetime.datetime.now())
        notified = threading.Event()

        def waiter():
            with task.condition:
                task.condition.wait_for(lambda: task.status == Status.PROCESSED, timeout=2)
                notified.set()

        t = threading.Thread(target=waiter)
        t.start()
        task.end_task()
        t.join(timeout=2)
        self.assertTrue(notified.is_set())

    def test_set_status_cancelled(self):
        task = self._make()
        task.set_status_cancelled()
        self.assertEqual(task.status, Status.CANCELLED)

    def test_set_status_cancelled_notifies_waiting_thread(self):
        task = self._make()
        notified = threading.Event()

        def waiter():
            with task.condition:
                task.condition.wait_for(lambda: task.status == Status.CANCELLED, timeout=2)
                notified.set()

        t = threading.Thread(target=waiter)
        t.start()
        task.set_status_cancelled()
        t.join(timeout=2)
        self.assertTrue(notified.is_set())

    def test_complete_task_enqueues_notice(self):
        task = Task(task_id=7, image_id=3, transformation_type='grayscale', output_id=99)
        task.complete_task()
        nq = NoticeQueue.getInstance()
        notice = nq.get_notice()
        self.assertEqual(notice, (99, 7))

    def test_callback_wrapper_enqueues_notice(self):
        task = Task(task_id=1, image_id=2, transformation_type='grayscale', output_id=55)
        task.callback_wrapper(None)
        nq = NoticeQueue.getInstance()
        notice = nq.get_notice()
        self.assertEqual(notice, (55, 1))

    def test_str_contains_key_fields(self):
        task = Task(task_id=3, image_id=5, transformation_type='gaussianBlurImage')
        s = str(task)
        self.assertIn('3', s)
        self.assertIn('5', s)
        self.assertIn('gaussianBlurImage', s)


if __name__ == '__main__':
    unittest.main()

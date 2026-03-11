"""Tests for the NoticeQueue singleton."""
import unittest

from src.core.notice_queue import NoticeQueue


class TestNoticeQueue(unittest.TestCase):
    """Tests for NoticeQueue add/get behaviour and singleton identity."""

    def setUp(self):
        # Reset singleton state between tests by clearing the queue
        nq = NoticeQueue.getInstance()
        while not nq.notice_queue.empty():
            nq.notice_queue.get_nowait()

    def test_add_and_get(self):
        nq = NoticeQueue.getInstance()
        nq.add_queue((1, 2))
        result = nq.get_notice()
        self.assertEqual(result, (1, 2))

    def test_singleton(self):
        a = NoticeQueue.getInstance()
        b = NoticeQueue.getInstance()
        self.assertIs(a, b)

    def test_sentinel_value(self):
        """(None, None) sentinel is passed through unchanged."""
        nq = NoticeQueue.getInstance()
        nq.add_queue((None, None))
        result = nq.get_notice()
        self.assertEqual(result, (None, None))

    def test_fifo_order(self):
        """Items come out in the same order they were added."""
        nq = NoticeQueue.getInstance()
        items = [(1, 10), (2, 20), (3, 30)]
        for item in items:
            nq.add_queue(item)
        results = [nq.get_notice() for _ in items]
        self.assertEqual(results, items)

    def test_multiple_items_independent(self):
        """Each get_notice call returns exactly one item."""
        nq = NoticeQueue.getInstance()
        nq.add_queue((7, 8))
        nq.add_queue((9, 10))
        first = nq.get_notice()
        second = nq.get_notice()
        self.assertNotEqual(first, second)


if __name__ == '__main__':
    unittest.main()

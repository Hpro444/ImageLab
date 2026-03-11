"""Tests for the Registry singleton."""
import unittest

from src.core.registry import Registry
from src.core.image_description import ImageDescription
from src.core.task import Task
from src.core.status import Status


class TestRegistry(unittest.TestCase):
    """Tests for Registry CRUD operations and singleton behaviour."""

    def setUp(self):
        Registry._reset()
        self.registry = Registry.getInstance()

    def tearDown(self):
        Registry._reset()

    def _make_image(self, image_id=0, path='dummy.jpg'):
        desc = ImageDescription(image_path=path, image_id=image_id)
        desc.mark_as_available()
        return desc

    def _make_task(self, task_id=0, image_id=0):
        return Task(task_id=task_id, image_id=image_id, transformation_type='gaussianBlurImage')

    def test_add_and_get_image(self):
        desc = self._make_image(image_id=0)
        self.registry.add_image(desc)
        result = self.registry.get_image_desc_by_id(0)
        self.assertIs(result, desc)

    def test_add_and_get_task(self):
        task = self._make_task(task_id=0)
        self.registry.add_task(task)
        result = self.registry.get_task_by_id(0)
        self.assertIs(result, task)

    def test_remove_image(self):
        desc = self._make_image(image_id=0)
        self.registry.add_image(desc)
        self.registry.remove_image(desc)
        self.assertIsNone(self.registry.get_image_desc_by_id(0))

    def test_get_image_by_nonexistent_id_returns_none(self):
        self.assertIsNone(self.registry.get_image_desc_by_id(999))

    def test_get_tasks_working_on_image(self):
        task = self._make_task(task_id=0, image_id=5)
        task.output_id = 6
        self.registry.add_task(task)
        # Match on input id
        self.assertIn(task, self.registry.get_tasks_working_on_image(5))
        # Match on output id
        self.assertIn(task, self.registry.get_tasks_working_on_image(6))
        # No match
        self.assertNotIn(task, self.registry.get_tasks_working_on_image(99))

    def test_last_ids_increment(self):
        self.assertEqual(0, self.registry.get_last_image_id())
        self.registry.add_image(self._make_image(0))
        self.assertEqual(1, self.registry.get_last_image_id())

        self.assertEqual(0, self.registry.get_last_task_id())
        self.registry.add_task(self._make_task(0))
        self.assertEqual(1, self.registry.get_last_task_id())

    def test_singleton(self):
        a = Registry.getInstance()
        b = Registry.getInstance()
        self.assertIs(a, b)

    def test_get_task_by_nonexistent_id_returns_none(self):
        self.assertIsNone(self.registry.get_task_by_id(999))

    def test_multiple_images_preserved_in_order(self):
        for i in range(3):
            self.registry.add_image(self._make_image(image_id=i, path=f'img{i}.jpg'))
        ids = [d.image_id for d in self.registry.image_registry]
        self.assertEqual(ids, [0, 1, 2])

    def test_remove_image_from_multi_image_registry(self):
        descs = [self._make_image(image_id=i) for i in range(3)]
        for d in descs:
            self.registry.add_image(d)
        self.registry.remove_image(descs[1])
        remaining_ids = [d.image_id for d in self.registry.image_registry]
        self.assertNotIn(1, remaining_ids)
        self.assertIn(0, remaining_ids)
        self.assertIn(2, remaining_ids)

    def test_get_tasks_working_on_image_empty(self):
        self.assertEqual([], self.registry.get_tasks_working_on_image(0))


if __name__ == '__main__':
    unittest.main()

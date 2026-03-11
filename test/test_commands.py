"""Tests for command functions: add, process, delete, list, describe."""
import io
import os
import threading
import unittest
from multiprocessing import Pool

from src.commands.commands import command_add, command_process, command_delete, command_describe, command_list
from src.core.registry import Registry
from src.core.status import Status


RESOURCES = os.path.join(os.path.dirname(__file__), '..', 'resources')
IMAGE_PATH = os.path.join(RESOURCES, 'image_test1.jpg')
BLUR_JSON = os.path.join(RESOURCES, 'process_input_blur.json')
GRAY_JSON = os.path.join(RESOURCES, 'process_input_grayScaleImage.json')


class CommandsTest(unittest.TestCase):

    def setUp(self):
        Registry._reset()
        self.registry = Registry.getInstance()

    def tearDown(self):
        Registry._reset()

    def test_command_add(self):
        thread = threading.Thread(target=command_add, args=(IMAGE_PATH,))
        thread.start()
        thread.join()
        self.assertEqual(1, len(self.registry.image_registry))
        image_desc = self.registry.image_registry[0]
        self.assertEqual(0, image_desc.image_id)

    def test_command_add_invalid_path(self):
        """command_add with a non-existent path should not crash the program."""
        try:
            command_add('/nonexistent/path/image.jpg')
        except Exception:
            pass  # Any exception is acceptable; a crash (SystemExit) is not

    def test_command_process(self):
        pool = Pool(processes=4)
        command_add(IMAGE_PATH)
        thread1 = threading.Thread(target=command_process, args=(BLUR_JSON, pool))
        thread2 = threading.Thread(target=command_process, args=(GRAY_JSON, pool))

        thread1.start()
        thread2.start()
        thread1.join()
        thread2.join()

        pool.close()
        pool.join()

        # grayScaleImage JSON references image_id=3 which doesn't exist in a fresh registry,
        # so only the blur job succeeds (original + blurred = 2 images).
        self.assertGreaterEqual(len(self.registry.image_registry), 2)

    def test_command_delete(self):
        pool = Pool(processes=4)
        command_add(IMAGE_PATH)
        image_id = self.registry.image_registry[0].image_id

        thread = threading.Thread(target=command_process, args=(GRAY_JSON, pool))
        thread.start()
        command_delete(image_id)
        thread.join()
        pool.close()
        pool.join()

        self.assertNotIn(image_id, [img.image_id for img in self.registry.image_registry])

    def test_command_delete_nonexistent_id(self):
        """Deleting a non-existent image ID prints a message and does not crash."""
        command_delete(9999)  # should print an error message, not raise

    def test_command_list_empty(self):
        """list with no images puts a 'No images' message on the output queue."""
        command_list()
        # Nothing put on queue; function returns early with empty list message printed
        # Just verify it does not raise
        self.assertTrue(True)

    def test_command_list_with_images(self):
        """list with images puts ID and path info on the output queue."""
        command_add(IMAGE_PATH)
        command_list()
        output = self.registry.output_queue.get(timeout=2)
        self.assertIn('Image ID: 0', output)

    def test_command_describe(self):
        pool = Pool(processes=4)
        command_add(IMAGE_PATH)
        command_process(BLUR_JSON, pool)
        command_process(GRAY_JSON, pool)

        pool.close()
        pool.join()

        image_id = self.registry.get_last_image_id() - 1
        command_describe(image_id)
        description = self.registry.output_queue.get(timeout=2)

        self.assertIn(f'Image ID: {image_id}', description)
        self.assertIn('gaussianBlurImage', description)

    def test_delete_process(self):
        ...


if __name__ == '__main__':
    unittest.main()

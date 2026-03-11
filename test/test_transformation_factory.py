"""Tests for TransformationFactory function mapping and argument formatting."""
import os
import unittest

import numpy as np

from src.core.registry import Registry
from src.core.image_description import ImageDescription
from src.transformations.transformation_factory import TransformationFactory
from src.transformations.transformations import grayScaleImage, gaussianBlurImage, adjustBrightness


RESOURCES = os.path.join(os.path.dirname(__file__), '..', 'resources')
IMAGE_PATH = os.path.join(RESOURCES, 'image_test1.jpg')


class TestTransformationFactory(unittest.TestCase):

    def setUp(self):
        Registry._reset()
        self.registry = Registry.getInstance()
        # Register a real image so format_argument can look it up
        desc = ImageDescription(image_path=IMAGE_PATH, image_id=0)
        desc.mark_as_available()
        self.registry.add_image(desc)

    def tearDown(self):
        Registry._reset()

    def test_return_function_grayscale(self):
        func = TransformationFactory.return_function('grayscale')
        self.assertEqual(func, grayScaleImage)

    def test_return_function_adjustbrightness(self):
        func = TransformationFactory.return_function('adjustbrightness')
        self.assertEqual(func, adjustBrightness)

    def test_return_function_default_returns_blur(self):
        func = TransformationFactory.return_function('gaussianBlurImage')
        self.assertEqual(func, gaussianBlurImage)

    def test_format_argument_grayscale(self):
        result = TransformationFactory.format_argument('grayscale', 'output_image', 0, {})
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 2)

    def test_format_argument_adjustbrightness(self):
        result = TransformationFactory.format_argument('adjustbrightness', 'output_image', 0, {'brightness': 50})
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 3)

    def test_format_argument_default(self):
        result = TransformationFactory.format_argument(
            'gaussianBlurImage', 'output_image', 0,
            {'kernel_size': [5, 5], 'sigma': 0.01}
        )
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 4)

    def test_return_function_case_insensitive_grayscale(self):
        """'GRAYSCALE' and 'GrayScale' both resolve to grayScaleImage."""
        from src.transformations.transformations import grayScaleImage
        self.assertEqual(TransformationFactory.return_function('GRAYSCALE'), grayScaleImage)
        self.assertEqual(TransformationFactory.return_function('GrayScale'), grayScaleImage)

    def test_return_function_case_insensitive_brightness(self):
        """'ADJUSTBRIGHTNESS' resolves to adjustBrightness."""
        from src.transformations.transformations import adjustBrightness
        self.assertEqual(TransformationFactory.return_function('ADJUSTBRIGHTNESS'), adjustBrightness)

    def test_format_argument_first_element_is_ndarray(self):
        """The first element returned by format_argument is always a numpy ndarray."""
        import numpy as np
        for call in [
            ('grayscale', 'out', 0, {}),
            ('adjustbrightness', 'out', 0, {'brightness': 50}),
            ('gaussianBlurImage', 'out', 0, {'kernel_size': [5, 5], 'sigma': 1}),
        ]:
            result = TransformationFactory.format_argument(*call)
            self.assertIsInstance(result[0], np.ndarray, msg=f"Failed for {call[0]}")

    def test_format_argument_kernel_size_is_tuple(self):
        """kernel_size is converted from list to tuple for gaussianBlurImage."""
        result = TransformationFactory.format_argument(
            'gaussianBlurImage', 'out', 0, {'kernel_size': [3, 3], 'sigma': 0}
        )
        self.assertIsInstance(result[2], tuple)


if __name__ == '__main__':
    unittest.main()

"""Tests for image transformation functions (grayscale, blur, brightness)."""
import os
import unittest

import cv2
import numpy as np

from src.transformations.transformations import grayScaleImage, gaussianBlurImage, adjustBrightness


OUTPUT_DIR = 'output/'


class TestTransformations(unittest.TestCase):
    """Direct tests for transformation functions, independent of Registry."""

    def setUp(self):
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        # Create a simple 10x10 BGR test image
        self.image = np.random.randint(0, 256, (10, 10, 3), dtype=np.uint8)

    def _cleanup(self, *names):
        for name in names:
            path = os.path.join(OUTPUT_DIR, name + '.jpg')
            if os.path.exists(path):
                os.remove(path)

    def test_grayscale_output_shape(self):
        """Grayscale output saved as a 2-D (H x W) image."""
        grayScaleImage(self.image, 'test_gray_shape')
        out = cv2.imread(os.path.join(OUTPUT_DIR, 'test_gray_shape.jpg'), cv2.IMREAD_GRAYSCALE)
        self.assertIsNotNone(out)
        self.assertEqual(len(out.shape), 2)
        self._cleanup('test_gray_shape')

    def test_grayscale_invalid_input(self):
        """Non-3-channel input raises ValueError."""
        gray_input = np.zeros((10, 10), dtype=np.uint8)
        with self.assertRaises(ValueError):
            grayScaleImage(gray_input, 'test_gray_invalid')

    def test_gaussian_blur_even_kernel_raises(self):
        """Even kernel size raises ValueError."""
        with self.assertRaises(ValueError):
            gaussianBlurImage(self.image, 'test_blur_even', kernel_size=(4, 4))

    def test_gaussian_blur_output_saved(self):
        """Blur output file is created on disk."""
        gaussianBlurImage(self.image, 'test_blur_saved', kernel_size=(5, 5), sigma=0)
        self.assertTrue(os.path.exists(os.path.join(OUTPUT_DIR, 'test_blur_saved.jpg')))
        self._cleanup('test_blur_saved')

    def test_adjust_brightness_clip(self):
        """Pixel values in the output are clipped to [0, 255]."""
        # Use a white image to stress the upper bound
        white = np.full((10, 10, 3), 255, dtype=np.uint8)
        adjustBrightness(white, 'test_bright_clip', brightness=10)
        out = cv2.imread(os.path.join(OUTPUT_DIR, 'test_bright_clip.jpg'))
        self.assertIsNotNone(out)
        self.assertLessEqual(int(out.max()), 255)
        self.assertGreaterEqual(int(out.min()), 0)
        self._cleanup('test_bright_clip')

    def test_adjust_brightness_output_saved(self):
        """Brightness output file is created on disk."""
        adjustBrightness(self.image, 'test_bright_saved', brightness=2)
        self.assertTrue(os.path.exists(os.path.join(OUTPUT_DIR, 'test_bright_saved.jpg')))
        self._cleanup('test_bright_saved')

    def test_gaussian_blur_preserves_dimensions(self):
        """Blur does not change image height and width."""
        h, w = self.image.shape[:2]
        gaussianBlurImage(self.image, 'test_blur_dims', kernel_size=(5, 5), sigma=1)
        out = cv2.imread(os.path.join(OUTPUT_DIR, 'test_blur_dims.jpg'))
        self.assertEqual(out.shape[0], h)
        self.assertEqual(out.shape[1], w)
        self._cleanup('test_blur_dims')

    def test_gaussian_blur_asymmetric_even_kernel_raises(self):
        """Even kernel size on either axis raises ValueError."""
        with self.assertRaises(ValueError):
            gaussianBlurImage(self.image, 'test_blur_asym', kernel_size=(5, 4))

    def test_grayscale_four_channel_raises(self):
        """4-channel (BGRA) input raises ValueError."""
        bgra = np.zeros((10, 10, 4), dtype=np.uint8)
        with self.assertRaises(ValueError):
            grayScaleImage(bgra, 'test_gray_4ch')

    def test_adjust_brightness_black_image(self):
        """Brightness on a fully-black image keeps all pixels at 0."""
        black = np.zeros((10, 10, 3), dtype=np.uint8)
        adjustBrightness(black, 'test_bright_black', brightness=5)
        out = cv2.imread(os.path.join(OUTPUT_DIR, 'test_bright_black.jpg'))
        self.assertIsNotNone(out)
        self.assertEqual(int(out.max()), 0)
        self._cleanup('test_bright_black')


if __name__ == '__main__':
    unittest.main()

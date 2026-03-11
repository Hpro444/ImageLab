"""Image transformation functions: grayscale, Gaussian blur, and brightness adjustment."""
import os
from multiprocessing import Lock, Value

import numpy as np
import cv2
# from scipy.ndimage import gaussian_filter BIGGEST SHIT EVER
from src.core.image_description import ImageDescription


def grayScaleImage(image: np.ndarray, output_name: str) -> None:
    """
    Convert a color image to grayscale and register it in the image registry.

    Args:
        image (np.ndarray): Input image as a 3D numpy array (height, width, channels).
        output_name (str): Name of the output image.
    """
    if len(image.shape) != 3 or image.shape[2] != 3:
        raise ValueError("Input image must be a 3D numpy array with shape (height, width, channels)")

    # Convert to grayscale
    gray_image = np.dot(image[..., :3], [0.2989, 0.5870, 0.1140])  # Grayscale conversion formula

    # Ensure the output directory exists
    output_dir = 'output/'
    os.makedirs(output_dir, exist_ok=True)  # Create the directory if it doesn't exist

    # Build the absolute path for the output image
    output_path = os.path.abspath(os.path.join(output_dir, f"{output_name}.jpg"))

    # Save the grayscale image
    cv2.imwrite(output_path, gray_image.astype(np.uint8))


def gaussianBlurImage(image: np.ndarray, output_name: str, kernel_size: tuple = (5, 5), sigma: float = 0) -> None:
    """
    Apply Gaussian blur to the input image.

    :param image: Input image as a NumPy array.
    :param output_name: Name of the output image.
    :param kernel_size: Size of the Gaussian kernel (width, height). Must be positive and odd.
    :param sigma: Standard deviation in X and Y direction. If 0, it is calculated from kernel size.
    """
    # Ensure kernel size has odd dimensions
    if kernel_size[0] % 2 == 0 or kernel_size[1] % 2 == 0:
        raise ValueError("Kernel size must have odd dimensions")

    # Apply Gaussian blur
    blurred_image = cv2.GaussianBlur(image, kernel_size, sigma)

    # Ensure the output directory exists
    output_dir = 'output/'
    os.makedirs(output_dir, exist_ok=True)  # Create the directory if it doesn't exist

    # Build the absolute path for the output image
    output_path = os.path.abspath(os.path.join(output_dir, f"{output_name}.jpg"))

    # Save the grayscale image
    cv2.imwrite(output_path, blurred_image.astype(np.uint8))


def adjustBrightness(image: np.ndarray, output_name: str, brightness: int = 50) -> None:
    """
    Adjusts the brightness of a given image by multiplying each pixel value by a specified factor.

    Args:
        image (np.ndarray): The input image to be adjusted.
        output_name (str): The desired name for the output image file.
        brightness (int, optional): The multiplier for adjusting the brightness. Defaults to 50.

    Returns:
        None

    Adjusts the brightness of the input image by scaling its pixel values and saves it as a JPEG file in the specified directory with the given output name.
    """
    mean_intensity = np.mean(image, axis=(0, 1), keepdims=True)
    image_array = (image - mean_intensity) * brightness + mean_intensity

    adjusted_image = np.clip(image_array, 0, 255)

    # Ensure the output directory exists
    output_dir = 'output/'
    os.makedirs(output_dir, exist_ok=True)  # Create the directory if it doesn't exist

    # Build the absolute path for the output image
    output_path = os.path.abspath(os.path.join(output_dir, f"{output_name}.jpg"))

    # Save the grayscale image
    cv2.imwrite(output_path, adjusted_image.astype(np.uint8))

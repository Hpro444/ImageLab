"""Factory mapping transformation type strings to OpenCV processing functions."""
import cv2

from src.core.registry import Registry
from src.transformations.transformations import grayScaleImage, adjustBrightness, gaussianBlurImage


class TransformationFactory:
    """Maps transformation type strings to callable image processing functions."""

    @staticmethod
    def return_function(transformation: str) -> callable:
        """
            Returns a transformation function based on the input type.

            Args:
                transformation (str): The type of transformation to perform ('grayscale', 'adjustbrightness', 'gaussianBlurImage').

            Returns:
                callable: A function that performs the specified transformation.
            """
        if transformation.lower() == 'grayscale':
            return grayScaleImage

        if transformation.lower() == 'adjustbrightness':
            return adjustBrightness

        else:
            return gaussianBlurImage

    @staticmethod
    def format_argument(transformation: str, output_name: str, image_id: int, parameters: dict) -> tuple:
        """
            Formats the arguments for a transformation function.

            Args:
                transformation (str): The type of transformation to perform.
                output_name (str): The name of the output image.
                image_id (int): The ID of the input image in the registry.
                parameters (dict): Additional parameters required by some transformations.

            Returns:
                tuple: A tuple containing the formatted arguments for the transformation function.
            """
        image_desc = Registry.getInstance().get_image_desc_by_id(image_id)
        image = cv2.imread(image_desc.image_path)

        if transformation.lower() == 'grayscale':
            return tuple((image, output_name))
        elif transformation.lower() == 'adjustbrightness':
            brightness = parameters['brightness']
            return tuple((image, output_name, brightness))
        else:
            kernel_size = tuple(parameters['kernel_size'])
            sigma = parameters['sigma']
            return tuple((image, output_name, kernel_size, sigma))


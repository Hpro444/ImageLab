"""Command implementations for the ImageLab REPL (add, process, delete, list, describe)."""
import copy
import json
import os
import shutil
from multiprocessing import Pool

import cv2

from src.core.image_description import ImageDescription
from src.core.registry import Registry
from src.core.status import Status
from src.core.task import Task


def command_add(image_path: str) -> None:
    """
        Adds a new image to the system by saving it locally and appending its description to the registry.

        This function reads an image from disk, saves it to a local directory, generates a description for the image,
        and then adds this description to the global image registry. The ID of the newly added image is also incremented
        and updated in the registry.

        Args:
            image_path (str): Path to the image file to be added.
        Returns:
            None
        """

    output_dir = 'output/'
    os.makedirs(output_dir, exist_ok=True)

    # Get the filename (including extension) from the image_path
    filename = os.path.basename(image_path)

    # Copy the image to the output directory with a new name (image.png)
    output_path = os.path.join(output_dir, filename)
    shutil.copy(image_path, output_path)

    registry = Registry.getInstance()
    desc = ImageDescription(image_path=output_path, image_id=registry.get_last_image_id())
    desc.mark_as_available()
    desc.set_size_before()
    registry.add_image(desc)


def read_json_file(file_path: str) -> dict:
    """
    Reads a JSON file and returns its contents as a Python dictionary.

    Parameters:
    ----------
    file_path : str
        The path to the JSON file to be read.

    Returns:
    -------
    dict
        A dictionary representing the contents of the JSON file.
    """

    # Open the JSON file in read mode, load its contents using json.load(), and return the resulting dictionary.
    with open(file_path, 'r') as f:
        data = json.load(f)
    return data


def command_process(json_path: str, pool: Pool) -> None:
    """
    Process an image transformation command from a JSON file
    :param json_path: Path to the JSON configuration file.
    :param pool: A thread pool object for concurrent processing.
    """
    data = read_json_file(json_path)
    registry = Registry.getInstance()
    task = Task(
        task_id=registry.get_last_task_id(),
        image_id=data['image_id'],
        transformation_type=data['transformation_type'],
        parameters=data['args'],
        output_location=data['output_image_name']
    )

    registry.getInstance().add_task(task)
    desc = registry.get_image_desc_by_id(data['image_id'])

    if desc is None:
        print(f"Image with ID {data['image_id']} has been deleted; task will not proceed, exit.")
        return

    updated_task_list = desc.task_list + [task]

    filter_list = copy.deepcopy(desc.types_of_applied_filters)
    filter_list.append(data['transformation_type'])

    descNew = ImageDescription(
        image_path='output/' + data['output_image_name'] + '.jpg',
        image_id=registry.get_last_image_id(),
        # task_list=desc.task_list,   # We pass the UPDATED task list, not this anymore
        task_list=updated_task_list,
        status=Status.PROCESSING,
        task_id=task.task_id,
        types_of_applied_filters=filter_list,
        image_size_before=desc.image_size_before
    )

    registry.add_image(descNew)
    task.output_id = descNew.image_id
    # Wait until the image descriptor's status is set to AVAILABLE
    with desc.condition:  # Acquire the condition lock
        while desc.status != Status.AVAILABLE and desc.status != Status.SCHEDULED:
            desc.condition.wait()  # Wait until notified and recheck the condition

    if desc.status == Status.SCHEDULED:
        task.set_status_cancelled()
        return

    # Proceed with processing once the image is available
    task.process(pool)


def command_delete(image_id: int) -> None:
    """
    Deletes an image from the system.
    - Marks the image as SCHEDULED FOR DELETION
    - Waits for all tasks using the image to complete
    - Deletes the image file and removes it from the registry

    Args:
        image_id (int): The ID of the image to delete.
    """
    registry = Registry.getInstance()
    image_desc = registry.get_image_desc_by_id(image_id)

    if image_desc is None:
        print(f"Image with ID {image_id} does not exist")
        return

    with image_desc.condition:
        if image_desc.status == Status.SCHEDULED:
            print(f"The given image with ID {image_id} is already scheduled for deletion!")
            pass
        image_desc.schedule_for_deletion()

    # Wait for all tasks using THIS EXACT IMAGE to complete
    tasks = registry.get_tasks_working_on_image(image_desc.image_id)
    for task in tasks:
        with task.condition:
            if task.status == Status.PROCESSING or task.status == Status.WAITING:
                task.condition.wait()

    # Delete the image file
    try:
        os.remove(image_desc.image_path)
        print(f"Image file {image_desc.image_path} deleted.")
    except FileNotFoundError:
        print(f"Image file {image_desc.image_path} not found.")
    except Exception as e:
        print(f"Error deleting image file: {e}")

    registry.remove_image(image_desc)


def command_list():
    """
    Lists all images in the registry.

    Prints:
        - Image ID
        - Path to the image
    """
    registry = Registry.getInstance()

    image_list = []
    with registry.image_lock:
        if not registry.image_registry:
            print("No images in the registry.")
            return image_list  # Return an empty list if no images found

        # Collect image details in a list
        for image_desc in registry.image_registry:
            image_list.append(f"Image ID: {image_desc.image_id}, Path: {image_desc.image_path}")

    # Join all elements on '\n' and put into the output queue
    registry.output_queue.put("\n".join(image_list))


def command_describe(image_id: int):
    """
    Describes an image by printing its details and the tasks that led to its creation.

    Args:
        image_id (int): The ID of the image to describe.
    """
    registry = Registry.getInstance()
    description = []

    image_desc = registry.get_image_desc_by_id(image_id)
    if image_desc is None:
        return f"Image with ID {image_id} does not exist."

    tasks = image_desc.task_list.copy()

    list_of_task_with_image_id = []
    for task in reversed(tasks):
        list_of_task_with_image_id.append((task, task.image_id))

    description.append(f"Image ID: {image_id} has the following tasks and images associated with it:")
    for task, image_id in list_of_task_with_image_id:
        description.append(f"Task: {task}, image: {image_id}")
        description.append(f"   Type: {task.transformation_type}")
        description.append(f"   Status: {task.status}")
        description.append(f"   Output Location: {task.output_location}")

    registry.output_queue.put("\n".join(description))

"""Entry point for the ImageLab REPL: initialises pool, background threads, and the command loop."""
import threading
from multiprocessing import Pool
from src.core.notice_queue import NoticeQueue
from src.core.registry import Registry
from src.core.thread_manager import ThreadManager
from src.commands.command_factory import CommandFactory


def process_command(command_str: str, pool: Pool, thread_manager: ThreadManager) -> None:
    """
    Processes a command string and dispatches it to the appropriate function.

    Args:
        command_str (str): The command string entered by the user.
        pool (Pool): The multiprocessing pool for processing tasks.
        thread_manager (ThreadManager): The multiprocessing thread manager used to join all threads on exit
    """
    tokens = command_str.strip().split()

    if not tokens:
        return

    if len(tokens) != 2 and tokens[0].lower() != 'list':
        print(CommandFactory.return_usage_message(tokens[0].lower()))
        return

    try:
        command = CommandFactory.return_function(tokens[0].lower())
        arg = CommandFactory.return_argument(tokens[0].lower(), tokens[1] if len(tokens) == 2 else None, pool)
        thread = threading.Thread(target=command, args=arg)
        thread.start()
        thread_manager.add_thread(thread)

    except ValueError:
        print(CommandFactory.return_usage_message(tokens[0].lower()))


def process_notice_Queue() -> None:
    """Consume (image_id, task_id) tuples from NoticeQueue and update image/task status.

    Runs in a background thread until a (None, None) sentinel is received.
    """
    notice_queue = NoticeQueue.getInstance()
    registry = Registry.getInstance()
    while True:
        image_id, task_id = notice_queue.get_notice()
        if image_id is None:
            break

        if image_id == -1:
            continue

        desc = registry.get_image_desc_by_id(image_id)
        desc.set_size_after()
        desc.mark_as_available()

        task = registry.get_task_by_id(task_id)
        task.end_task()


def process_output_Queue() -> None:
    """Drain the output queue and print each message to stdout.

    Runs in a background thread until a None sentinel is received.
    """
    registry = Registry.getInstance()
    while True:
        output = registry.output_queue.get()
        if output is None:
            break
        print(output)
        registry.output_queue.task_done()


if __name__ == '__main__':
    registry = Registry.getInstance()
    thread_manager = ThreadManager()
    # Initialize the multiprocessing pool
    pool = Pool(processes=4)

    thread = threading.Thread(target=process_output_Queue)
    thread_manager.add_thread(thread)
    thread.start()

    thread = threading.Thread(target=process_notice_Queue)
    thread_manager.add_thread(thread)
    thread.start()

    try:
        # Main loop to continuously process user commands
        while True:
            command_str = input("Enter command (add, process, delete, list, describe, exit): ")
            if command_str.lower().strip() == 'exit':
                print("Exiting...")
                break

            # Process the command with the pool
            process_command(command_str, pool, thread_manager)

    finally:
        # Ensure the pool and threads are closed properly upon exiting
        registry.output_queue.put(None)  # None ends the process_output_Queue thread
        NoticeQueue.getInstance().add_queue((None, None))
        thread_manager.join_all_threads()
        pool.close()
        pool.join()

# add ../resources/image_test1.jpg
# add ../resources/image_test2.jpg
#
# process ../resources/process_input_blur.json
# process ../resources/process_input_grayScaleImage.json
#
# list
#
# describe 2
#
# delete 2
#
# exit

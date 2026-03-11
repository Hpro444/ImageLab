"""Factory mapping REPL command strings to their implementation functions."""
from multiprocessing import Pool
from typing import Tuple

from src.commands.commands import command_add, command_process, command_list, command_delete, command_describe


class CommandFactory:
    """Maps command strings to callables and builds their argument tuples."""

    @staticmethod
    def return_function(command: str) -> callable:
        """
            Returns a command function based on the input type.

            Args:
                command (str): The input command.

            Returns:
                callable: A function that performs the specified command.
            """
        if command.lower() == 'add':
            return command_add

        if command.lower() == 'process':
            return command_process

        if command.lower() == 'list':
            return command_list

        if command.lower() == 'delete':
            return command_delete

        if command.lower() == 'describe':
            return command_describe

    @staticmethod
    def return_argument(command: str, argument: str | None, pool: Pool = None) -> tuple:
        """Build the argument tuple for a command function.

        Args:
            command (str): The command name.
            argument (str | None): The raw string argument from user input.
            pool (Pool | None): The multiprocessing pool, required for 'process'.

        Returns:
            tuple: Arguments ready to be unpacked into the command function.

        Raises:
            ValueError: If the argument cannot be converted to the expected type.
        """
        if command.lower() == 'delete' or command.lower() == 'describe':
            try:
                return tuple((int(argument),))
            except ValueError:
                raise ValueError

        if command.lower() == 'process':
            return tuple((argument, pool))

        elif command.lower() == 'list':
            return tuple()

        else:
            return tuple((argument,))

    @staticmethod
    def return_usage_message(command: str) -> str:
        """Return a usage hint string for the given command.

        Args:
            command (str): The command name.

        Returns:
            str: A short usage message, or an empty string for unknown commands.
        """
        if command.lower() == 'add':
            return 'add <image_path>'

        if command.lower() == 'process':
            return 'process <json_path>'

        if command.lower() == 'delete':
            return 'delete <image_id>'

        if command.lower() == 'describe':
            return 'delete <image_id>'

from prompt_toolkit import PromptSession

from owlix.terminal.banner import display_banner
from owlix.terminal.prompt import get_prompt

import os

from owlix.shell.parser import parse_command
from owlix.shell.dispatcher import dispatch
from owlix.shell.registry import load_builtin_commands, register_command
from owlix.shell.history import CommandHistory
from owlix.shell.context import Context
from owlix.commands.data import create_data_handler




def start_terminal():

    load_builtin_commands()
    history = CommandHistory()
    context = Context()
    register_command("data", create_data_handler(context))

    display_banner()
    session = PromptSession()

    while True:
        try:
            raw = session.prompt(get_prompt)
            parsed = parse_command(raw)

            if parsed is None:
                continue

            if parsed["command"] == "exit":
                break

            history.add(raw)
            dispatch(parsed)

        except KeyboardInterrupt:
            print()
        except EOFError:
            print()
            break

    print("Owlix session closed.")


if __name__ == "__main__":
    start_terminal()
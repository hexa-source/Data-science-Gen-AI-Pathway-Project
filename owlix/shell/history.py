
from pathlib import Path
import argparse



class CommandHistory:
    """Persistent command history for OWLIX."""

    def __init__(self, history_file=None):
        default_path = Path.home()/ "Desktop"/ "flexisaf"/ "classification" / "owlix"/ ".docs" / "history.txt"
        self.history_file = Path(history_file) if history_file else default_path
        self.commands = []
        self.load()

    def add(self, command):
        self.commands.append(command)
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
        with self.history_file.open("a", encoding="utf-8") as file:
            file.write(command + "\n")

    def load(self):
        if self.history_file.exists():
            self.commands = self.history_file.read_text(
                encoding="utf-8"
            ).splitlines()

    def get_all(self):
        return list(self.commands)

    def get_last(self, count=10):
        return self.commands[-count:] if count > 0 else []

    def search(self, keyword):
        return [
            command for command in self.commands
            if keyword.casefold() in command.casefold()
        ]

    def clear(self):
        self.commands.clear()
        if self.history_file.exists():
            self.history_file.unlink()





def create_history_handler(history):
    """
    Create a history command handler connected to an
    existing CommandHistory instance.

    Usage:
      history
      history -n 20
      history -s KEYWORD
      history -c
    """

    def history_command(arguments):

        parser = argparse.ArgumentParser(
            prog="history",
            description="Display and manage OCTORA command history."
        )

        options = parser.add_mutually_exclusive_group()

        options.add_argument(
            "-n", "--number",
            type=int,
            help="Display the last N commands."
        )

        options.add_argument(
            "-s", "--search",
            metavar="KEYWORD",
            help="Search command history."
        )

        options.add_argument(
            "-c", "--clear",
            action="store_true",
            help="Clear command history."
        )

        try:
            args = parser.parse_args(arguments)
        except SystemExit:
            return

        # Clear command history.
        if args.clear:
            history.clear()
            print("OCTORA: command history cleared.")
            return

        # Display the most recent N commands.
        if args.number is not None:

            if args.number <= 0:
                print("history: number must be greater than zero")
                return

            commands = history.get_last(args.number)

        # Search command history.
        elif args.search is not None:

            commands = history.search(args.search)

        # Display all commands.
        else:
            commands = history.get_all()

        if not commands:
            print("OCTORA: no history entries found.")
            return

        # Display the commands with line numbers.
        for index, command in enumerate(commands, start=1):
            print(f"{index:5}  {command}")

    return history_command


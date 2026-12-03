
from owlix.shell.registry import get_command
from owlix.shell.external import execute_external_command


def dispatch(parsed_command):
    if not parsed_command:
        return

    command = parsed_command["command"]
    arguments = parsed_command.get("arguments", [])

    # First, check OCTORA's built-in command registry.
    handler = get_command(command)

    if handler is not None:
        try:
            handler(arguments)
        except KeyboardInterrupt:
            print(f"\n{command}: interrupted")
        except Exception as exc:
            print(f"{command}: unexpected error: {exc}")

        return

    # If it is not built in, try the operating system.
    try:
        execute_external_command(command, arguments)

    except KeyboardInterrupt:
        print(f"\n{command}: interrupted")

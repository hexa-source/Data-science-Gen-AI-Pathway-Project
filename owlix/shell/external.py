

import shutil
import subprocess


def execute_external_command(command, arguments):
    """
    Execute an external operating-system command.

    Args:
        command (str): Name of the executable.
        arguments (list): Arguments passed to the executable.

    Returns:
        bool: True if the executable was found and executed,
              False if it was not found.
    """

    # Check whether the executable exists in the system PATH.
    executable = shutil.which(command)

    if executable is None:
        print(f"{command}: command not found")
        return False

    try:
        # Execute the external program.
        process = subprocess.run(
            [executable, *arguments],
            check=False
        )

        # Report unsuccessful execution.
        if process.returncode != 0:
            print(
                f"{command}: process exited "
                f"with status {process.returncode}"
            )

        return True

    except FileNotFoundError:
        print(f"{command}: executable not found")
    except PermissionError:
        print(f"{command}: permission denied")
    except OSError as exc:
        print(f"{command}: execution error: {exc}")

    return False

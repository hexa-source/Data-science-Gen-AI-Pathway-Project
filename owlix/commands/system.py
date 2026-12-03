


import getpass
import argparse
import platform

import os
import stat
from pathlib import Path


def whoami_command(arguments):
    """
    Display the current operating-system username.

    Usage:
      whoami
    """

    if arguments:
        print("whoami: this command does not accept arguments")
        return

    try:
        username = getpass.getuser()
        print(username)

    except Exception as exc:
        print(f"whoami: unable to determine username: {exc}")






def uname_command(arguments):
    """
    Display operating-system information.

    Usage:
      uname
      uname -a
      uname -s
      uname -n
      uname -r
      uname -v
      uname -m
      uname -p
    """

    parser = argparse.ArgumentParser(
        prog="uname",
        description="Display system information."
    )

    parser.add_argument(
        "-a", "--all",
        action="store_true",
        help="Display all available system information."
    )

    parser.add_argument(
        "-s", "--kernel-name",
        action="store_true",
        help="Display the operating-system name."
    )

    parser.add_argument(
        "-n", "--nodename",
        action="store_true",
        help="Display the network hostname."
    )

    parser.add_argument(
        "-r", "--release",
        action="store_true",
        help="Display the operating-system release."
    )

    parser.add_argument(
        "-v", "--version",
        action="store_true",
        help="Display the operating-system version."
    )

    parser.add_argument(
        "-m", "--machine",
        action="store_true",
        help="Display the machine architecture."
    )

    parser.add_argument(
        "-p", "--processor",
        action="store_true",
        help="Display the processor information."
    )

    try:
        args = parser.parse_args(arguments)
    except SystemExit:
        return

    system = platform.system()
    node = platform.node()
    release = platform.release()
    version = platform.version()
    machine = platform.machine()
    processor = platform.processor() or "unknown"

    # Default behaviour.
    selected = any([
        args.all,
        args.kernel_name,
        args.nodename,
        args.release,
        args.version,
        args.machine,
        args.processor
    ])

    if not selected:
        print(system)
        return

    # Display all information.
    if args.all:
        print(
            system,
            node,
            release,
            version,
            machine,
            processor
        )
        return

    results = []

    if args.kernel_name:
        results.append(system)

    if args.nodename:
        results.append(node)

    if args.release:
        results.append(release)

    if args.version:
        results.append(version)

    if args.machine:
        results.append(machine)

    if args.processor:
        results.append(processor)

    print(" ".join(results))




def chmod_command(arguments):
    """
    Change file permissions using numeric notation.

    Usage:
      chmod 755 FILE
      chmod 644 FILE
      chmod 700 FILE
      chmod -v 755 FILE
    """

    parser = argparse.ArgumentParser(
        prog="chmod",
        description="Change file permissions."
    )

    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Display each permission change."
    )

    parser.add_argument(
        "mode",
        help="Permission mode, e.g. 755 or 644."
    )

    parser.add_argument(
        "files",
        nargs="+",
        help="Files or directories to modify."
    )

    try:
        args = parser.parse_args(arguments)
    except SystemExit:
        return

    # Validate numeric permission mode.
    if (
        not args.mode.isdigit()
        or len(args.mode) not in (3, 4)
        or any(digit not in "01234567" for digit in args.mode)
    ):
        print("chmod: invalid mode; use an octal mode such as 755 or 644")
        return

    mode = int(args.mode, 8)

    # Windows has limited support for Unix permission bits.
    is_windows = os.name == "nt"

    if is_windows and mode & (stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH):
        print(
            "chmod: warning: Windows does not support full Unix-style "
            "execute permissions."
        )

    for filename in args.files:

        path = Path(filename).expanduser()

        try:
            if not path.exists() and not path.is_symlink():
                print(
                    f"chmod: cannot access '{path}': "
                    "No such file or directory"
                )
                continue

            os.chmod(path, mode)

            if args.verbose:
                print(f"mode of '{path}' changed to {args.mode}")

        except PermissionError:
            print(f"chmod: changing permissions of '{path}': Permission denied")

        except FileNotFoundError:
            print(f"chmod: cannot access '{path}': No such file or directory")

        except OSError as exc:
            print(f"chmod: cannot change permissions of '{path}': {exc}")

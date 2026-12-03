

import os
import argparse
import re
from email.utils import parseaddr
from pathlib import Path

from owlix.config.settings import get_setting, set_setting
from owlix.version import __version__


def owlix_config_command(arguments):
    """
    Manage OCTORA configuration settings.

    Usage:
      owlix config
      owlix config --list
      owlix config --username
      owlix config --username NAME
      owlix config --email
      owlix config --email ADDRESS
      owlix config --reset-username
      owlix config --reset-email
    """

    parser = argparse.ArgumentParser(
        prog="owlix config",
        description="Manage OWLIX configuration."
    )

    parser.add_argument(
        "--list",
        action="store_true",
        help="List available configuration settings."
    )

    parser.add_argument(
        "--username",
        nargs="?",
        const="__display__",
        help="Display or set the OWLIX username."
    )

    parser.add_argument(
        "--email",
        nargs="?",
        const="__display__",
        help="Display or set the OWLIX email."
    )

    parser.add_argument(
        "--reset-username",
        action="store_true",
        help="Reset the OWLIX username."
    )

    parser.add_argument(
        "--reset-email",
        action="store_true",
        help="Reset the OWLIX email."
    )

    try:
        args = parser.parse_args(arguments)
    except SystemExit:
        return

    operations = [
        args.list,
        args.username is not None,
        args.email is not None,
        args.reset_username,
        args.reset_email
    ]

    if sum(operations) > 1:
        print("owlix config: specify only one operation at a time")
        return

    try:

        # List available configuration settings.
        if args.list:

            print("OWLIX Configuration Settings")
            print("-----------------------------")
            print("username")
            print("email")
            return

        # Display current configuration.
        if not any(operations):

            username = get_setting("username")
            email = get_setting("email")

            print("OWLIX Configuration")
            print("--------------------")
            print(f"Username: {username or 'Not configured'}")
            print(f"Email:    {email or 'Not configured'}")
            return

        # Display or set username.
        if args.username is not None:

            if args.username == "__display__":
                print(get_setting("username") or "Username not configured")
                return

            username = args.username.strip()

            if not username:
                print("owlix config: username cannot be empty")
                return

            if len(username) > 32:
                print("owlix config: username must not exceed 32 characters")
                return

            if not re.fullmatch(r"[A-Za-z0-9_.-]+", username):
                print("owlix config: invalid username")
                return

            set_setting("username", username)
            print(f"OWLIX: username set to '{username}'.")
            return

        # Display or set email.
        if args.email is not None:

            if args.email == "__display__":
                print(get_setting("email") or "Email not configured")
                return

            address = args.email.strip()

            parsed_name, parsed_address = parseaddr(address)

            if (
                not address
                or len(address) > 254
                or parsed_name
                or parsed_address != address
                or not re.fullmatch(
                    r"[^@\s]+@[^@\s]+\.[^@\s]+",
                    address
                )
            ):
                print("owlix config: invalid email address")
                return

            set_setting("email", address)
            print(f"OWLIX: email set to '{address}'.")
            return

        # Reset username.
        if args.reset_username:
            set_setting("username", "")
            print("OWLIX: username reset.")
            return

        # Reset email.
        if args.reset_email:
            set_setting("email", "")
            print("OWLIX: email reset.")
            return

    except RuntimeError as exc:
        print(f"owlix config: {exc}")





def owlix_command(arguments):
    """
    OWLIX application management command.

    Usage:
      owlix [OPTIONS]
      owlix config [OPTIONS]
    """

    parser = argparse.ArgumentParser(
        prog="owlix",
        description="OWLIX application management interface.",
        add_help=False
    )

    parser.add_argument(
        "--list",
        action="store_true",
        help="List available OWLIX commands."
    )

    parser.add_argument(
    "--doc",
    action="store_true",
    help="Open the OWLIX documentation."
    )

    parser.add_argument(
        "--version",
        action="store_true",
        help="Display OWLIX version."
    )

    parser.add_argument(
        "-h", "--help",
        action="store_true",
        help="Display help information."
    )

    # Handle global options.
    if not arguments or arguments[0].startswith("-"):

        try:
            args = parser.parse_args(arguments)
        except SystemExit:
            return

        if args.version:
            print(f"OWLIX version {__version__}")
            return

        if args.list:
            print("Available OWLIX commands:")
            print("  config")
            return
        

        if args.help or not arguments:
            parser.print_help()
            print("\nAvailable subcommands:")
            print("  config    Manage OWLIX configuration")
            return
        if args.doc:
            doc_path = Path("~/Desktop/flexisaf/classification/owlix/.docs/index.html").expanduser()

            if not doc_path.exists():
                print("owlix: documentation file not found.")
                return

            try:
                os.startfile(doc_path)

            except OSError as exc:
                print(f"owlix: unable to open documentation: {exc}")

            return

    # Handle subcommands.
    subcommand = arguments[0]

    if subcommand == "config":
        owlix_config_command(arguments[1:])
        return

    print(f"owlix: unknown subcommand '{subcommand}'")

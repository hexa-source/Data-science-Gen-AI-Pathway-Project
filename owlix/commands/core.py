import argparse
import shutil
from pathlib import Path
import subprocess
import os
import stat
from datetime import datetime


def _build_cp_parser():
    parser = argparse.ArgumentParser(
        
        prog="cp",
        description="This is command is for copying of files and directories. Usage available below."
    )

    parser.add_argument(
        "-r", "-R", "--recursive",
        action="store_true",
        help="copy directories recursively"
    )

    overwrite = parser.add_mutually_exclusive_group()
    overwrite.add_argument(
        "-i", "--interactive",
        action="store_true",
        help="prompt before overwriting"
    )
    overwrite.add_argument(
        "-f", "--force","-FORCE",
        action="store_true",
        help="Force copy file/folder ; attempt to replace destination"
    )
    overwrite.add_argument(
        "-n", "--no-clobber",
        action="store_true",
        help="do not overwrite an existing destination(nocobbler avoid overwriting and existing file)"
    )

    parser.add_argument(
        "-u", "-UPDATE","--update",
        action="store_true",
        help="copy only if source is newer or destination is missing"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="output and explain what is being done"
    )
    parser.add_argument("source", help="source file or directory")
    parser.add_argument("destination", help="destination path")
    return parser


def _is_inside(path, directory):
    """True when path resolves to directory or one of its descendants."""
    try:
        path.resolve().relative_to(directory.resolve())
        return True
    except (ValueError, OSError, RuntimeError):
        return False


def _confirm_overwrite(destination):
    answer = input(f"cp: overwrite '{destination}'? (y/n): ")
    return answer.strip().casefold() in {"y", "yes"}


def cp_command(arguments):
    """
    Copy files or directories.

    Usage:
      cp SOURCE DESTINATION
      cp -r SOURCE_DIRECTORY DESTINATION
      cp [-i | -f | -n] [-u] [-v] SOURCE DESTINATION

    Options:
      -r, -R, --recursive  Copy directories recursively.
      -i, --interactive    Ask before overwriting.
      -f, --force          Do not prompt; attempt to replace destination.
      -n, --no-clobber     Never overwrite an existing destination.
      -u, --update         Copy only if source is newer or destination is missing.
      -v, --verbose        Print each copy operation.
    """
    parser = _build_cp_parser()

    try:
        args = parser.parse_args(arguments)
    except SystemExit:
        # argparse raises SystemExit for --help and invalid arguments.
        # Keep that behaviour inside OWLIX rather than closing the shell.
        return

    source = Path(args.source).expanduser()
    destination = Path(args.destination).expanduser()

    if not source.exists() and not source.is_symlink():
        print(f"cp: cannot stat '{source}': No such file or directory")
        return

    if source.is_dir() and not source.is_symlink() and not args.recursive:
        print(f"cp: -r not specified; omitting directory '{source}'")
        return

    try:
        # Copying a directory into itself (or a child of itself) is unsafe.
        if source.is_dir() and not source.is_symlink():
            if _is_inside(destination, source):
                print("cp: cannot copy a directory into itself")
                return

        # If DESTINATION is a directory, place the source inside it.
        if destination.exists() and destination.is_dir():
            destination = destination / source.name

        if destination.exists() or destination.is_symlink():
            try:
                if source.samefile(destination):
                    print(f"cp: '{source}' and '{destination}' are the same file")
                    return
            except OSError:
                pass

            if args.no_clobber:
                if args.verbose:
                    print(f"cp: not overwriting '{destination}'")
                return

            if args.update:
                try:
                    if source.stat().st_mtime <= destination.stat().st_mtime:
                        if args.verbose:
                            print(f"cp: '{destination}' is up to date")
                        return
                except OSError:
                    pass

            if args.interactive and not _confirm_overwrite(destination):
                return

        if source.is_dir() and not source.is_symlink():
            if destination.exists() and not destination.is_dir():
                if not args.force:
                    print(
                        f"cp: cannot overwrite non-directory "
                        f"'{destination}' with directory"
                    )
                    return
                destination.unlink()

            # Merge into an existing destination directory, like cp -r.
            shutil.copytree(
                source,
                destination,
                dirs_exist_ok=destination.exists(),
                copy_function=shutil.copy2
            )
        else:
            # Do not create missing parent directories automatically:
            # ordinary cp expects the destination parent to exist.
            shutil.copy2(source, destination, follow_symlinks=True)

        if args.verbose:
            print(f"'{source}' -> '{destination}'")

    except PermissionError:
        print(f"cp: permission denied: '{destination}'")
    except FileNotFoundError as exc:
        print(f"cp: {exc}")
    except IsADirectoryError:
        print(f"cp: cannot overwrite directory '{destination}' with a file")
    except OSError as exc:
        print(f"cp: {exc}")




def _build_mv_parser():
    parser = argparse.ArgumentParser(
        prog="mv",
        description="Move or rename files and directories."
    )

    overwrite = parser.add_mutually_exclusive_group()

    overwrite.add_argument(
        "-i", "--interactive",
        action="store_true",
        help="prompt before overwriting, for user choice"
    )

    overwrite.add_argument(
        "-f", "--force", "-FORCE",
        action="store_true",
        help="do not prompt before overwriting, forcefully delete"
    )

    overwrite.add_argument(
        "-n", "--no-clobber",
        action="store_true",
        help="do not overwrite existing destinations if exist"
    )

    parser.add_argument(
        "-u", "--update", "-UPDATE",
        action="store_true",
        help="move only if source is newer"
    )

    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="explain what is being done"
    )

    parser.add_argument("source")
    parser.add_argument("destination")

    return parser


def mv_command(arguments):
    """
    Move or rename files and directories.

    Usage:
        mv SOURCE DESTINATION
        mv -i SOURCE DESTINATION
        mv -f SOURCE DESTINATION
        mv -n SOURCE DESTINATION
        mv -u SOURCE DESTINATION
        mv -v SOURCE DESTINATION
    """

    try:
        args = _build_mv_parser().parse_args(arguments)
    except SystemExit:
        return

    source = Path(args.source).expanduser()
    destination = Path(args.destination).expanduser()

    # Validate source
    if not source.exists() and not source.is_symlink():
        print(f"mv: cannot stat '{source}': No such file or directory")
        return

    try:
        # Destination directory handling
        if destination.exists() and destination.is_dir():
            destination = destination / source.name

        # Prevent moving a directory into itself
        if source.is_dir() and not source.is_symlink():
            try:
                destination.resolve().relative_to(source.resolve())
                print("mv: cannot move a directory into itself")
                return
            except ValueError:
                pass

        destination_exists = (
            destination.exists() or destination.is_symlink()
        )

        if destination_exists:

            # Same-file protection
            try:
                if source.samefile(destination):
                    print("mv: source and destination are the same file")
                    return
            except OSError:
                pass

            # No overwrite
            if args.no_clobber:
                if args.verbose:
                    print(f"mv: not overwriting '{destination}'")
                return

            # Update option
            if args.update:
                if source.stat().st_mtime <= destination.stat().st_mtime:
                    if args.verbose:
                        print(f"mv: '{destination}' is up to date")
                    return

            # Interactive overwrite
            if args.interactive:
                answer = input(
                    f"mv: overwrite '{destination}'? (y/n): "
                ).strip().lower()

                if answer not in ("y", "yes"):
                    return

        # Move operation
        shutil.move(str(source), str(destination))

        if args.verbose:
            print(f"'{source}' -> '{destination}'")

    except PermissionError:
        print(f"mv: permission denied: '{destination}'")

    except FileNotFoundError as exc:
        print(f"mv: {exc}")

    except OSError as exc:
        print(f"mv: {exc}")

def _build_explorer_parser():
    parser = argparse.ArgumentParser(
                description="This command is for opening file explorer. Usage available below."
    )

    parser.add_argument(
        "explorer",
        action="store_true",
        help="open file explorer"
    )




def explorer_command(arguments):
    """
    Open a directory in Windows File Explorer.

    Usage:
      explorer
      explorer .
      explorer DIRECTORY
    """

    # Use the current directory when no argument is supplied.
    if not arguments:
        target = Path.cwd()
    else:
        target = Path(arguments[0]).expanduser()

    # Convert the path into an absolute path.
    target = target.resolve()

    # Check whether the path exists.
    if not target.exists():
        print(f"explorer: '{target}': No such file or directory")
        return

    # Open the directory or file using Windows Explorer.
    try:
        os.startfile(str(target))

    except OSError as exc:
        print(f"explorer: cannot open '{target}': {exc}")


def rm_command(arguments):
    """
    Remove files and directories.

    Usage:
      rm FILE
      rm -r DIRECTORY
      rm -f FILE
      rm -i FILE
      rm -d EMPTY_DIRECTORY
      rm -rf DIRECTORY
    """

    if not arguments:
        print("rm: missing operand")
        return

    # Command options.
    recursive = False
    force = False
    interactive = False
    remove_empty = False
    verbose = False

    paths = []

    # Read command options.
    for argument in arguments:

        if argument in ("-r", "-R", "--recursive"):
            recursive = True

        elif argument in ("-f", "--force"):
            force = True

        elif argument in ("-i", "--interactive"):
            interactive = True

        elif argument in ("-d", "--dir"):
            remove_empty = True

        elif argument in ("-v", "--verbose"):
            verbose = True

        elif argument.startswith("-") and argument != "-":
            print(f"rm: invalid option '{argument}'")
            return

        else:
            paths.append(argument)

    if not paths:
        if force:
            return

        print("rm: missing operand")
        return

    # Process each supplied path.
    for item in paths:

        path = Path(item).expanduser()

        try:
            # Handle missing paths.
            if not path.exists() and not path.is_symlink():

                if force:
                    continue

                print(f"rm: cannot remove '{path}': No such file or directory")
                continue

            # Prevent accidental removal of filesystem roots.
            if path.resolve() == Path(path.anchor):
                print(f"rm: refusing to remove root directory '{path}'")
                continue

            # Handle interactive confirmation.
            if interactive:
                answer = input(f"rm: remove '{path}'? (y/n): ")

                if answer.strip().casefold() not in ("y", "yes"):
                    continue

            # Handle symbolic links without following them.
            if path.is_symlink():
                path.unlink()

            # Remove directories.
            elif path.is_dir():

                if recursive:
                    shutil.rmtree(path)

                elif remove_empty:
                    path.rmdir()

                else:
                    print(
                        f"rm: cannot remove '{path}': "
                        "Is a directory"
                    )
                    continue

            # Remove ordinary files.
            else:
                path.unlink()

            if verbose:
                print(f"removed '{path}'")

        except PermissionError:
            if not force:
                print(f"rm: cannot remove '{path}': Permission denied")

        except FileNotFoundError:
            if not force:
                print(f"rm: cannot remove '{path}': No such file or directory")

        except OSError as exc:
            print(f"rm: cannot remove '{path}': {exc}")




def cd_command(arguments):
    """
    Change the current working directory.

    Usage:
      cd DIRECTORY
      cd ..
      cd ~
    """

    # Display the current directory if no argument is provided.
    if not arguments:
        print(Path.cwd())
        return

    # Get the directory supplied by the user.
    target = arguments[0]

    # Expand ~ to the user's home directory.
    target = Path(target).expanduser()

    try:
        # Change OCTORA's working directory.
        os.chdir(target)

        # Display the new working directory.
        print(Path.cwd())

    except FileNotFoundError:
        print(f"cd: {target}: No such file or directory")

    except NotADirectoryError:
        print(f"cd: {target}: Not a directory")

    except PermissionError:
        print(f"cd: {target}: Permission denied")

    except OSError as exc:
        print(f"cd: {exc}")


from pathlib import Path


def mkdir_command(arguments):
    """
    Create directories.

    Usage:
      mkdir DIRECTORY
      mkdir DIRECTORY1 DIRECTORY2
      mkdir -p DIRECTORY
    """

    if not arguments:
        print("mkdir: missing operand")
        return

    # Check whether the user supplied the -p option.
    parents = False

    directories = []

    for argument in arguments:
        if argument in ("-p", "--parents"):
            parents = True
        else:
            directories.append(argument)

    if not directories:
        print("mkdir: missing operand")
        return

    # Process each directory supplied by the user.
    for directory in directories:

        path = Path(directory).expanduser()

        try:
            if parents:
                # Create parent directories where necessary.
                path.mkdir(parents=True, exist_ok=True)

            else:
                # Create only the requested directory.
                path.mkdir()

            print(f"mkdir: created directory '{path}'")

        except FileExistsError:
            print(f"mkdir: cannot create directory '{path}': File exists")

        except FileNotFoundError:
            print(f"mkdir: cannot create directory '{path}': No such file or directory")

        except NotADirectoryError:
            print(f"mkdir: invalid path '{path}': Not a directory")

        except PermissionError:
            print(f"mkdir: cannot create directory '{path}': Permission denied")

        except OSError as exc:
            print(f"mkdir: {exc}")


def tree_command(arguments):
    """
    Display directory structures in a tree format.

    Usage:
      tree
      tree DIRECTORY
      tree -a
      tree -d
      tree -L 2
      tree -f
    """

    if len(arguments) > 1 and not arguments[0].startswith("-"):
        target = Path(arguments[0]).expanduser()
        options = arguments[1:]
    elif arguments and not arguments[0].startswith("-"):
        target = Path(arguments[0]).expanduser()
        options = arguments[1:]
    else:
        target = Path.cwd()
        options = arguments

    show_hidden = "-a" in options
    directories_only = "-d" in options
    full_paths = "-f" in options

    max_depth = None

    if "-L" in options:
        try:
            index = options.index("-L")
            max_depth = int(options[index + 1])

            if max_depth < 0:
                print("tree: depth must be non-negative")
                return

        except (IndexError, ValueError):
            print("tree: invalid depth")
            return

    if not target.exists():
        print(f"tree: '{target}': No such file or directory")
        return

    if not target.is_dir():
        print(f"tree: '{target}' is not a directory")
        return

    print(target.resolve())

    def display_directory(directory, prefix="", depth=0):

        if max_depth is not None and depth >= max_depth:
            return

        try:
            entries = sorted(
                directory.iterdir(),
                key=lambda item: (not item.is_dir(), item.name.casefold())
            )

        except PermissionError:
            print(prefix + "└── [Permission denied]")
            return

        if not show_hidden:
            entries = [
                item for item in entries
                if not item.name.startswith(".")
            ]

        if directories_only:
            entries = [item for item in entries if item.is_dir()]

        for index, item in enumerate(entries):

            is_last = index == len(entries) - 1

            connector = "└── " if is_last else "├── "

            display_name = str(item.resolve()) if full_paths else item.name

            if item.is_dir():
                display_name += "/"

            print(prefix + connector + display_name)

            if item.is_dir() and not item.is_symlink():
                extension = "    " if is_last else "│   "

                display_directory(
                    item,
                    prefix + extension,
                    depth + 1
                )

    display_directory(target)


def ls_command(arguments):
    """
    List files and directories.

    Usage:
      ls
      ls DIRECTORY
      ls -a
      ls -l
      ls -la
      ls -lh
      ls -R
    """

    show_hidden = False
    long_format = False
    human_readable = False
    recursive = False

    paths = []

    # Read command options.
    for argument in arguments:

        if argument == "-a":
            show_hidden = True

        elif argument == "-l":
            long_format = True

        elif argument == "-h":
            human_readable = True

        elif argument == "-R":
            recursive = True

        elif argument.startswith("-") and argument != "-":
            print(f"ls: invalid option '{argument}'")
            return

        else:
            paths.append(argument)

    if not paths:
        paths = ["."]

    def format_size(size):

        if not human_readable:
            return str(size)

        units = ["B", "KB", "MB", "GB", "TB"]

        size = float(size)

        for unit in units:
            if size < 1024 or unit == units[-1]:
                return f"{size:.1f}{unit}"

            size /= 1024

    def list_directory(directory):

        try:
            entries = sorted(
                directory.iterdir(),
                key=lambda item: item.name.casefold()
            )

        except PermissionError:
            print(f"ls: cannot open directory '{directory}': Permission denied")
            return

        if not show_hidden:
            entries = [
                item for item in entries
                if not item.name.startswith(".")
            ]

        for item in entries:

            if long_format:

                try:
                    information = item.stat()
                    permissions = stat.filemode(information.st_mode)
                    size = format_size(information.st_size)

                    modified = datetime.fromtimestamp(
                        information.st_mtime
                    ).strftime("%Y-%m-%d %H:%M")

                    print(
                        f"{permissions} "
                        f"{size:>10} "
                        f"{modified} "
                        f"{item.name}"
                    )

                except OSError as exc:
                    print(f"ls: {item}: {exc}")

            else:
                suffix = "/" if item.is_dir() else ""
                print(f"{item.name}{suffix}")

        if recursive:

            for item in entries:

                if item.is_dir() and not item.is_symlink():

                    print(f"\n{item}:")
                    list_directory(item)

    for path_string in paths:

        path = Path(path_string).expanduser()

        if not path.exists() and not path.is_symlink():
            print(f"ls: cannot access '{path}': No such file or directory")
            continue

        if path.is_dir():
            if len(paths) > 1 or recursive:
                print(f"\n{path}:")

            list_directory(path)

        else:
            print(path.name)


def touch_command(arguments):
    """
    Create files or update their timestamps.

    Usage:
      touch FILE
      touch FILE1 FILE2
    """

    if not arguments:
        print("touch: missing file operand")
        return

    for filename in arguments:

        path = Path(filename).expanduser()

        try:
            # Create an empty file if it does not exist.
            # Otherwise, update its access and modification times.
            path.touch(exist_ok=True)

            print(f"touched '{path}'")

        except FileNotFoundError:
            print(
                f"touch: cannot touch '{path}': "
                "No such file or directory"
            )

        except PermissionError:
            print(
                f"touch: cannot touch '{path}': "
                "Permission denied"
            )

        except IsADirectoryError:
            print(
                f"touch: cannot touch '{path}': "
                "Is a directory"
            )

        except OSError as exc:
            print(f"touch: {exc}")

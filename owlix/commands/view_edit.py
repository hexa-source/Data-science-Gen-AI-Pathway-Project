
import os
import shutil
import subprocess
import argparse
from pathlib import Path
import difflib



def nano_command(arguments):
    """
    Open a file using the GNU Nano text editor.

    Usage:
      nano FILE
      nano FILE1 FILE2
    """

    if not arguments:
        print("nano: missing file operand")
        return

    # Check whether GNU Nano is installed.
    nano_path = shutil.which("nano")

    if nano_path is None:
        print("nano: GNU Nano is not installed or not in PATH")
        return

    # Resolve the supplied file paths.
    files = [str(Path(item).expanduser().resolve()) for item in arguments]

    try:
        # Launch Nano and allow it to use the terminal.
        subprocess.run(
            [nano_path, *files],
            check=False
        )

    except OSError as exc:
        print(f"nano: unable to launch editor: {exc}")



def cat_command(arguments):
    """
    Display the contents of files.

    Usage:
      cat FILE
      cat FILE1 FILE2
    """

    if not arguments:
        print("cat: missing file operand")
        return

    for filename in arguments:

        path = Path(filename).expanduser()

        try:
            with path.open("r", encoding="utf-8") as file:
                print(file.read(), end="")

        except FileNotFoundError:
            print(f"cat: {path}: No such file or directory")

        except IsADirectoryError:
            print(f"cat: {path}: Is a directory")

        except PermissionError:
            print(f"cat: {path}: Permission denied")

        except UnicodeDecodeError:
            print(f"cat: {path}: Cannot decode file as UTF-8")

        except OSError as exc:
            print(f"cat: {path}: {exc}")


def less_command(arguments):
    """
    View files one page at a time.

    Usage:
      less FILE
      less FILE1 FILE2
    """

    if not arguments:
        print("less: missing file operand")
        return

    less_path = shutil.which("less")

    if less_path is None:
        print("less: pager is not installed or not in PATH")
        return

    files = []

    for filename in arguments:

        path = Path(filename).expanduser()

        if not path.exists():
            print(f"less: {path}: No such file or directory")
            continue

        if path.is_dir():
            print(f"less: {path}: Is a directory")
            continue

        files.append(str(path.resolve()))

    if not files:
        return

    try:
        subprocess.run(
            [less_path, *files],
            check=False
        )

    except OSError as exc:
        print(f"less: unable to start pager: {exc}")

def head_command(arguments):
    """
    Display the first lines of a file.

    Usage:
      head FILE
      head -n NUMBER FILE
    """

    number_of_lines = 10
    files = []

    index = 0

    while index < len(arguments):

        argument = arguments[index]

        if argument in ("-n", "--lines"):

            if index + 1 >= len(arguments):
                print("head: option requires a line count")
                return

            try:
                number_of_lines = int(arguments[index + 1])

                if number_of_lines < 0:
                    print("head: line count cannot be negative")
                    return

            except ValueError:
                print("head: invalid line count")
                return

            index += 2

        else:
            files.append(argument)
            index += 1

    if not files:
        print("head: missing file operand")
        return

    for filename in files:

        path = Path(filename).expanduser()

        try:
            with path.open("r", encoding="utf-8") as file:

                if len(files) > 1:
                    print(f"==> {path} <==")

                for line_number, line in enumerate(file):

                    if line_number >= number_of_lines:
                        break

                    print(line, end="")

        except FileNotFoundError:
            print(f"head: {path}: No such file or directory")

        except IsADirectoryError:
            print(f"head: {path}: Is a directory")

        except PermissionError:
            print(f"head: {path}: Permission denied")

        except UnicodeDecodeError:
            print(f"head: {path}: Cannot decode file as UTF-8")

        except OSError as exc:
            print(f"head: {path}: {exc}")

from collections import deque


def tail_command(arguments):
    """
    Display the last lines of a file.

    Usage:
      tail FILE
      tail -n NUMBER FILE
    """

    number_of_lines = 10
    files = []

    index = 0

    while index < len(arguments):

        argument = arguments[index]

        if argument in ("-n", "--lines"):

            if index + 1 >= len(arguments):
                print("tail: option requires a line count")
                return

            try:
                number_of_lines = int(arguments[index + 1])

                if number_of_lines < 0:
                    print("tail: line count cannot be negative")
                    return

            except ValueError:
                print("tail: invalid line count")
                return

            index += 2

        else:
            files.append(argument)
            index += 1

    if not files:
        print("tail: missing file operand")
        return

    for filename in files:

        path = Path(filename).expanduser()

        try:
            with path.open("r", encoding="utf-8") as file:

                if len(files) > 1:
                    print(f"==> {path} <==")

                last_lines = deque(file, maxlen=number_of_lines)

                for line in last_lines:
                    print(line, end="")

        except FileNotFoundError:
            print(f"tail: {path}: No such file or directory")

        except IsADirectoryError:
            print(f"tail: {path}: Is a directory")

        except PermissionError:
            print(f"tail: {path}: Permission denied")

        except UnicodeDecodeError:
            print(f"tail: {path}: Cannot decode file as UTF-8")

        except OSError as exc:
            print(f"tail: {path}: {exc}")

def wc_command(arguments):
    """
    Count lines, words, bytes, or characters in files.

    Usage:
      wc FILE
      wc -l FILE
      wc -w FILE
      wc -c FILE
      wc -m FILE
    """

    parser = argparse.ArgumentParser(
        prog="wc",
        description="Count lines, words, bytes, or characters."
    )

    parser.add_argument("-l", "--lines", action="store_true")
    parser.add_argument("-w", "--words", action="store_true")
    parser.add_argument("-c", "--bytes", action="store_true")
    parser.add_argument("-m", "--chars", action="store_true")
    parser.add_argument("files", nargs="+")

    try:
        args = parser.parse_args(arguments)
    except SystemExit:
        return

    selected_options = (
        args.lines or args.words or args.bytes or args.chars
    )

    totals = {
        "lines": 0,
        "words": 0,
        "bytes": 0,
        "chars": 0
    }

    successful_files = 0

    for filename in args.files:

        path = Path(filename).expanduser()

        try:
            raw_data = path.read_bytes()
            text = raw_data.decode("utf-8")

            line_count = text.count("\n")
            word_count = len(text.split())
            byte_count = len(raw_data)
            char_count = len(text)

            totals["lines"] += line_count
            totals["words"] += word_count
            totals["bytes"] += byte_count
            totals["chars"] += char_count

            successful_files += 1

            if selected_options:
                results = []

                if args.lines:
                    results.append(str(line_count))

                if args.words:
                    results.append(str(word_count))

                if args.bytes:
                    results.append(str(byte_count))

                if args.chars:
                    results.append(str(char_count))

            else:
                results = [
                    str(line_count),
                    str(word_count),
                    str(byte_count)
                ]

            print(" ".join(results), filename)

        except FileNotFoundError:
            print(f"wc: {path}: No such file or directory")

        except IsADirectoryError:
            print(f"wc: {path}: Is a directory")

        except PermissionError:
            print(f"wc: {path}: Permission denied")

        except UnicodeDecodeError:
            print(f"wc: {path}: Cannot decode as UTF-8")

        except OSError as exc:
            print(f"wc: {path}: {exc}")

    if len(args.files) > 1 and successful_files > 0:

        if selected_options:
            results = []

            if args.lines:
                results.append(str(totals["lines"]))

            if args.words:
                results.append(str(totals["words"]))

            if args.bytes:
                results.append(str(totals["bytes"]))

            if args.chars:
                results.append(str(totals["chars"]))

        else:
            results = [
                str(totals["lines"]),
                str(totals["words"]),
                str(totals["bytes"])
            ]

        print(" ".join(results), "total")

def diff_command(arguments):
    """
    Compare two text files.

    Usage:
      diff FILE1 FILE2
      diff -u FILE1 FILE2
      diff -i FILE1 FILE2
    """

    parser = argparse.ArgumentParser(
        prog="diff",
        description="Compare two text files."
    )

    parser.add_argument(
        "-u", "--unified",
        action="store_true",
        help="display unified differences"
    )

    parser.add_argument(
        "-i", "--ignore-case",
        action="store_true",
        help="ignore case differences"
    )

    parser.add_argument(
        "file1"
    )

    parser.add_argument(
        "file2"
    )

    try:
        args = parser.parse_args(arguments)
    except SystemExit:
        return

    first_path = Path(args.file1).expanduser()
    second_path = Path(args.file2).expanduser()

    try:
        with first_path.open("r", encoding="utf-8") as file:
            first_lines = file.readlines()

        with second_path.open("r", encoding="utf-8") as file:
            second_lines = file.readlines()

        if args.ignore_case:
            first_lines = [line.casefold() for line in first_lines]
            second_lines = [line.casefold() for line in second_lines]

        if args.unified:

            differences = difflib.unified_diff(
                first_lines,
                second_lines,
                fromfile=str(first_path),
                tofile=str(second_path)
            )

        else:

            differences = difflib.ndiff(
                first_lines,
                second_lines
            )

        output = list(differences)

        if output:
            print("".join(output), end="")
        else:
            print("Files are identical.")

    except FileNotFoundError as exc:
        print(f"diff: {exc.filename}: No such file or directory")

    except IsADirectoryError as exc:
        print(f"diff: {exc.filename}: Is a directory")

    except PermissionError as exc:
        print(f"diff: {exc.filename}: Permission denied")

    except UnicodeDecodeError:
        print("diff: cannot decode file as UTF-8")

    except OSError as exc:
        print(f"diff: {exc}")



def sort_command(arguments):
    """
    Sort lines in a text file.

    Usage:
      sort FILE
      sort -r FILE
      sort -n FILE
      sort -u FILE
      sort -f FILE
    """

    parser = argparse.ArgumentParser(
        prog="sort",
        description="Sort lines in a text file."
    )

    parser.add_argument(
        "-r", "--reverse",
        action="store_true",
        help="sort in reverse order"
    )

    parser.add_argument(
        "-n", "--numeric",
        action="store_true",
        help="sort numerically"
    )

    parser.add_argument(
        "-u", "--unique",
        action="store_true",
        help="remove duplicate lines"
    )

    parser.add_argument(
        "-f", "--ignore-case",
        action="store_true",
        help="ignore case when sorting"
    )

    parser.add_argument("file")

    try:
        args = parser.parse_args(arguments)
    except SystemExit:
        return

    path = Path(args.file).expanduser()

    try:
        with path.open("r", encoding="utf-8") as file:
            lines = file.readlines()

        if args.numeric:

            try:
                lines.sort(
                    key=lambda line: float(line.strip()),
                    reverse=args.reverse
                )

            except ValueError:
                print("sort: cannot perform numeric sorting on non-numeric data")
                return

        elif args.ignore_case:

            lines.sort(
                key=str.casefold,
                reverse=args.reverse
            )

        else:

            lines.sort(reverse=args.reverse)

        if args.unique:
            unique_lines = []
            seen = set()

            for line in lines:
                key = line.casefold() if args.ignore_case else line

                if key not in seen:
                    seen.add(key)
                    unique_lines.append(line)

            lines = unique_lines

        for line in lines:
            print(line, end="")

    except FileNotFoundError:
        print(f"sort: {path}: No such file or directory")

    except IsADirectoryError:
        print(f"sort: {path}: Is a directory")

    except PermissionError:
        print(f"sort: {path}: Permission denied")

    except UnicodeDecodeError:
        print(f"sort: {path}: Cannot decode file as UTF-8")

    except OSError as exc:
        print(f"sort: {exc}")


def uniq_command(arguments):
    """
    Report or remove adjacent repeated lines.

    Usage:
      uniq FILE
      uniq -c FILE
      uniq -d FILE
      uniq -u FILE
      uniq -i FILE
    """

    parser = argparse.ArgumentParser(
        prog="uniq",
        description="Filter adjacent repeated lines."
    )

    parser.add_argument(
        "-c", "--count",
        action="store_true",
        help="Prefix lines with their repetition count."
    )

    parser.add_argument(
        "-d", "--repeated",
        action="store_true",
        help="Print only repeated lines."
    )

    parser.add_argument(
        "-u", "--unique",
        action="store_true",
        help="Print only lines that are not repeated."
    )

    parser.add_argument(
        "-i", "--ignore-case",
        action="store_true",
        help="Ignore differences in letter case."
    )

    parser.add_argument("file")

    try:
        args = parser.parse_args(arguments)
    except SystemExit:
        return

    path = Path(args.file).expanduser()

    try:
        with path.open("r", encoding="utf-8") as file:
            lines = file.readlines()

        groups = []

        for line in lines:
            comparison = line.casefold() if args.ignore_case else line

            if groups and groups[-1][0] == comparison:
                groups[-1][2] += 1
            else:
                groups.append([comparison, line, 1])

        for comparison, original_line, count in groups:

            if args.repeated and count == 1:
                continue

            if args.unique and count > 1:
                continue

            if args.count:
                print(f"{count:7} {original_line}", end="")
            else:
                print(original_line, end="")

    except FileNotFoundError:
        print(f"uniq: {path}: No such file or directory")

    except IsADirectoryError:
        print(f"uniq: {path}: Is a directory")

    except PermissionError:
        print(f"uniq: {path}: Permission denied")

    except UnicodeDecodeError:
        print(f"uniq: {path}: Cannot decode file as UTF-8")

    except OSError as exc:
        print(f"uniq: {exc}")




def cut_command(arguments):
    """
    Extract selected characters or fields from each line.

    Usage:
      cut -d "," -f 1 FILE
      cut -d "," -f 1,3 FILE
      cut -c 1-5 FILE
    """

    parser = argparse.ArgumentParser(
        prog="cut",
        description="Extract selected portions of each line."
    )

    parser.add_argument(
        "-d", "--delimiter",
        default="\t",
        help="Field delimiter (default: tab)."
    )

    parser.add_argument(
        "-f", "--fields",
        help="Selected field numbers, e.g. 1,3 or 2-4."
    )

    parser.add_argument(
        "-c", "--characters",
        help="Selected character positions, e.g. 1-5 or 2,4."
    )

    parser.add_argument("file")

    try:
        args = parser.parse_args(arguments)
    except SystemExit:
        return

    if bool(args.fields) == bool(args.characters):
        print("cut: specify exactly one of -f or -c")
        return

    def parse_selection(selection):
        selected = set()

        for part in selection.split(","):
            part = part.strip()

            if "-" in part:
                start, end = part.split("-", 1)
                start = int(start) if start else 1
                end = int(end) if end else None

                if start < 1 or (end is not None and end < start):
                    raise ValueError

                if end is None:
                    selected.update(range(start, 1000000))
                else:
                    selected.update(range(start, end + 1))
            else:
                position = int(part)

                if position < 1:
                    raise ValueError

                selected.add(position)

        return sorted(selected)

    try:
        selection = parse_selection(
            args.fields if args.fields else args.characters
        )

        path = Path(args.file).expanduser()

        with path.open("r", encoding="utf-8") as file:
            for line in file:
                content = line.rstrip("\r\n")

                if args.fields:
                    parts = content.split(args.delimiter)

                    result = [
                        parts[position - 1]
                        for position in selection
                        if position <= len(parts)
                    ]

                    print(args.delimiter.join(result))

                else:
                    result = [
                        content[position - 1]
                        for position in selection
                        if position <= len(content)
                    ]

                    print("".join(result))

    except ValueError:
        print("cut: invalid field or character selection")

    except FileNotFoundError:
        print(f"cut: {path}: No such file or directory")

    except IsADirectoryError:
        print(f"cut: {path}: Is a directory")

    except PermissionError:
        print(f"cut: {path}: Permission denied")

    except UnicodeDecodeError:
        print(f"cut: {path}: Cannot decode file as UTF-8")

    except OSError as exc:
        print(f"cut: {exc}")



def echo_command(arguments):
    """
    Display text in the terminal.

    Usage:
      echo TEXT
      echo -n TEXT
      echo -e TEXT
      echo -E TEXT
    """

    newline = True
    interpret_escapes = False
    text_parts = []

    index = 0

    # Process command options.
    while index < len(arguments):

        argument = arguments[index]

        if argument == "-n" and not text_parts:
            newline = False

        elif argument == "-e" and not text_parts:
            interpret_escapes = True

        elif argument == "-E" and not text_parts:
            interpret_escapes = False

        else:
            text_parts.extend(arguments[index:])
            break

        index += 1

    # Combine the remaining arguments into one string.
    output = " ".join(text_parts)

    # Interpret selected escape sequences.
    if interpret_escapes:

        escape_sequences = {
            r"\n": "\n",
            r"\t": "\t",
            r"\r": "\r",
            r"\\": "\\",
        }

        for escape, replacement in escape_sequences.items():
            output = output.replace(escape, replacement)

    # Display the output.
    if newline:
        print(output)
    else:
        print(output, end="")

import shlex


def parse_command(raw_command):
    """
    Tokenize one OWLIX command line.

    Returns:
        None for an empty/malformed command, otherwise:
        {"command": "cp", "arguments": ["-r", "source", "destination"]}

    Quoted paths remain a single argument:
        cp "my data.csv" "backup folder"
    """
    if not raw_command or not raw_command.strip():
        return None

    try:
        tokens = shlex.split(raw_command, posix=True)
    except ValueError as exc:
        print(f"Syntax error: {exc}")
        return None

    if not tokens:
        return None

    return {
        "command": tokens[0],
        "arguments": tokens[1:],
    }

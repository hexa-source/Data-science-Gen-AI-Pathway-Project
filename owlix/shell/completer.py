from owlix.shell.registry import list_commands

def complete_command(text):
    """Return registered command names beginning with text."""
    return [name for name in list_commands() if name.startswith(text)]


def complete_path(text):
    """Return filesystem path suggestions for a partially typed path."""
    from pathlib import Path

    raw = Path(text).expanduser()
    parent = raw.parent if str(raw.parent) not in ("", ".") else Path(".")
    prefix = raw.name

    try:
        matches = [str(item) for item in parent.iterdir()
                   if item.name.startswith(prefix)]
    except OSError:
        return []

    return sorted(matches)

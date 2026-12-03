

import json
import os
import tempfile
from pathlib import Path


# OWLIX's personal configuration directory.
CONFIG_DIR = Path.home() / ".owlix"

# Main configuration file.
CONFIG_FILE = CONFIG_DIR / "config.json"


DEFAULT_SETTINGS = {
    "username": "",
    "email": ""
}


def load_settings():
    """
    Load OWLIX settings from the configuration file.
    """

    if not CONFIG_FILE.exists():
        return DEFAULT_SETTINGS.copy()

    try:
        with CONFIG_FILE.open("r", encoding="utf-8") as file:
            settings = json.load(file)

        if not isinstance(settings, dict):
            raise ValueError("Configuration must be a JSON object.")

        # Preserve defaults for settings not yet stored.
        result = DEFAULT_SETTINGS.copy()
        result.update(settings)

        return result

    except (json.JSONDecodeError, OSError, ValueError) as exc:
        raise RuntimeError(
            f"Unable to load OWLIX configuration: {exc}"
        ) from exc


def save_settings(settings):
    """
    Save OWLIX settings to the configuration file.

    Uses a temporary file to reduce the risk of leaving
    a partially written configuration.
    """

    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    temporary_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=CONFIG_DIR,
            delete=False
        ) as file:

            json.dump(settings, file, indent=4)
            file.write("\n")
            temporary_path = Path(file.name)

        os.replace(temporary_path, CONFIG_FILE)

    except OSError as exc:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)

        raise RuntimeError(
            f"Unable to save OWLIX configuration: {exc}"
        ) from exc


def get_setting(key):
    """
    Retrieve one configuration setting.
    """

    settings = load_settings()
    return settings.get(key)


def set_setting(key, value):
    """
    Update and persist one configuration setting.
    """

    if key not in DEFAULT_SETTINGS:
        raise KeyError(f"Unknown OWLIX setting: {key}")

    settings = load_settings()
    settings[key] = value

    save_settings(settings)

    return value

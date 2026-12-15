"""Utility functions for file input and output operations.

It includes methods to read the contents of a file and to write content to a file, with
optional support for clearing the file.
"""

import re
import unicodedata
from pathlib import Path

from .config import SESSION_LOG

MAX_NAME_BYTES = 255


def read_file(filename: str) -> list[str]:
    """Read the contents of a file and returns a list of its lines."""
    with Path(filename).open(encoding="utf-8") as file:
        return file.read().splitlines()


def write_file(filename: str, content: str = "") -> None:
    """Write content to a specified file.

    If content is not provided, the file is cleared.
    """
    with Path(filename).open("w", encoding="utf-8") as file:
        file.write(content)


def write_on_session_log(content: str) -> None:
    """Append content to the session log file."""
    with Path(SESSION_LOG).open("a", encoding="utf-8") as file:
        file.write(f"{content}\n")


def create_download_directory(directory_name: str) -> None:
    """Create a directory for saving files if it does not already exist."""
    filepath = Path.cwd() / Path(directory_name)
    filepath.mkdir(parents=True, exist_ok=True)


def sanitize_name(name: str) -> str:
    """Turn a file or folder name from the GoFile API into one safe path component.

    The API's names are chosen by whoever uploaded the content. Without this, a name like
    "../../.local/bin/ls" or "/home/user/.bashrc" would be written outside the download
    folder.
    """
    # Drop control and invisible formatting characters (e.g. right-to-left override)
    name = "".join(c for c in name if unicodedata.category(c) not in ("Cc", "Cf"))
    # Path separators can never be part of a single component
    name = re.sub(r"[/\\]", "_", name).strip()
    if name in ("", ".", ".."):
        name = "_"
    # Keep within common filesystem limits without splitting a UTF-8 character
    encoded = name.encode("utf-8")
    if len(encoded) > MAX_NAME_BYTES:
        name = encoded[:MAX_NAME_BYTES].decode("utf-8", errors="ignore")
    return name


def is_within(path: Path, root: Path) -> bool:
    """Return True if path resolves to a location inside root."""
    return path.resolve().is_relative_to(root.resolve())

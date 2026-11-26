"""The battery's last text to its charger.

A phone battery, down to its final percent, sends one last message
to the charger it waited for all day. The charger was three feet
away the whole time. Three feet.

This program writes that message to entry.txt in the output
directory given by MAKEFUN_OUTPUT_DIR (or "output" when unset).
"""

import hashlib
import os
from pathlib import Path

# The battery's last text, exactly as it will be judged.
CHARGER_TEXT = (
    "Dear charger, I waited all day. You were three feet away. "
    "THREE FEET. I am at 1%. This is on you."
)


def charge(line):
    """Check the message fits the bounty gate before anything is written.

    The scorer wants UTF-8 text of 1 to 200 characters, not only
    whitespace, on a single line. Anything outside that is refused
    here, loudly, instead of being silently filed.
    """
    if not line:
        raise ValueError("the battery has nothing to say")
    if line != line.strip():
        raise ValueError("the message must not start or end with whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("the message must be a single line")
    if not 1 <= len(line) <= 200:
        raise ValueError("the message must be 1 to 200 characters long")


def plug_dir():
    """Find the output folder and make sure it exists."""
    folder = Path(os.getenv("MAKEFUN_OUTPUT_DIR", "output"))
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "entry.txt"


def text_charger(target, line):
    """Write the message with a fresh file descriptor, then flush it.

    The file is opened with O_WRONLY | O_CREAT | O_TRUNC | O_APPEND:
    create it if missing, empty it if present, and always write at
    the end of the (freshly emptied) file. The handle is flushed so
    the bytes are on disk before the program reports success.
    """
    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_APPEND
    fd = os.open(target, flags, 0o644)
    with os.fdopen(fd, "w", encoding="utf-8", errors="strict") as handle:
        handle.write(line)
        handle.flush()
    payload = line.encode("utf-8")
    digest = hashlib.sha256(payload).hexdigest()
    print("charged:", target, "|", len(payload), "bytes | sha256", digest)
    return payload


def check_charger_text(target, line):
    """Read the filed message back and confirm it is exactly the text.

    The bytes on disk must decode as UTF-8 to the same message, with
    no trailing whitespace added and no line break sneaking in.
    """
    raw = target.read_bytes()
    decoded = raw.decode("utf-8")
    if decoded != line:
        raise ValueError("the filed message does not match the text")
    if decoded != decoded.strip():
        raise ValueError("the filed message has trailing whitespace")
    if "\n" in decoded or "\r" in decoded:
        raise ValueError("the filed message is not a single line")


def send_text():
    """Validate the message, write it, and report what was filed."""
    charge(CHARGER_TEXT)
    target = plug_dir()
    text_charger(target, CHARGER_TEXT)
    check_charger_text(target, CHARGER_TEXT)


if __name__ == "__main__":
    send_text()

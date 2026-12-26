"""Postal codes and vehicle registration plates."""

from __future__ import annotations

import re

_POSTAL_RE = re.compile(r"^\d{5}$")

# Common plate formats: ABC-123, ABC-1234, AB-1234, and the newer
# three-letter series with a leading digit block is intentionally not
# guessed at — contributions for regional formats are welcome.
_PLATE_RE = re.compile(r"^[A-Z]{2,3}-?\d{3,4}$")


def is_valid_postal_code(value: str) -> bool:
    """Return True if *value* is a 5-digit Pakistani postal code."""
    return isinstance(value, str) and bool(_POSTAL_RE.match(value.strip()))


def is_valid_plate(value: str) -> bool:
    """Return True if *value* matches a common Pakistani plate format.

    Accepts forms like ``LEA-1234``, ``ABC-123`` and ``AB-1234``
    (case-insensitive, dash optional).
    """
    if not isinstance(value, str):
        return False
    return bool(_PLATE_RE.match(value.strip().upper().replace(" ", "")))


def format_plate(value: str) -> str:
    """Return the canonical ``ABC-1234`` plate form. Raises ValueError."""
    if not is_valid_plate(value):
        raise ValueError(f"Invalid vehicle plate: {value!r}")
    compact = value.strip().upper().replace(" ", "").replace("-", "")
    letters = re.match(r"^[A-Z]+", compact).group(0)  # type: ignore[union-attr]
    return f"{letters}-{compact[len(letters):]}"

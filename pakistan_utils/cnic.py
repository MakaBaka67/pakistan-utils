"""CNIC (Computerised National Identity Card) validation and formatting.

A CNIC number has 13 digits, conventionally written ``XXXXX-XXXXXXX-X``.
The final digit encodes gender: odd for male, even for female. This module
validates structure only — it cannot verify that a number was issued.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

_DIGITS_RE = re.compile(r"^\d{13}$")


def _digits(value: str) -> str:
    return re.sub(r"[\s-]", "", value.strip())


def is_valid_cnic(value: str) -> bool:
    """Return True if *value* is a structurally valid CNIC number.

    Accepts the dashed (``35202-1234567-1``) or plain 13-digit form.
    """
    if not isinstance(value, str):
        return False
    digits = _digits(value)
    if not _DIGITS_RE.match(digits):
        return False
    # All-identical digits are never issued.
    return len(set(digits)) > 1


def format_cnic(value: str) -> str:
    """Return the canonical ``XXXXX-XXXXXXX-X`` form. Raises ValueError."""
    if not is_valid_cnic(value):
        raise ValueError(f"Invalid CNIC number: {value!r}")
    d = _digits(value)
    return f"{d[:5]}-{d[5:12]}-{d[12]}"


@dataclass(frozen=True)
class CnicInfo:
    """Basic, publicly documented facts derivable from a CNIC number."""

    formatted: str
    gender: str  # "male" or "female", from the final digit's parity


def parse_cnic(value: str) -> CnicInfo:
    """Parse a CNIC number into its formatted form and gender. Raises ValueError."""
    formatted = format_cnic(value)
    gender = "male" if int(formatted[-1]) % 2 == 1 else "female"
    return CnicInfo(formatted=formatted, gender=gender)

"""Pakistan IBAN validation (ISO 13616).

A Pakistani IBAN is 24 characters: ``PK`` + 2 check digits + 4-letter bank
code + 16-digit account number, e.g. ``PK36SCBL0000001123456702``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

_IBAN_RE = re.compile(r"^PK\d{2}[A-Z]{4}\d{16}$")


def _compact(value: str) -> str:
    return re.sub(r"\s", "", value.strip()).upper()


def _mod97(iban: str) -> int:
    rearranged = iban[4:] + iban[:4]
    numeric = "".join(
        str(int(ch, 36)) if ch.isalpha() else ch for ch in rearranged
    )
    return int(numeric) % 97


def is_valid_iban(value: str) -> bool:
    """Return True if *value* is a valid Pakistani IBAN (mod-97 checksum)."""
    if not isinstance(value, str):
        return False
    iban = _compact(value)
    return bool(_IBAN_RE.match(iban)) and _mod97(iban) == 1


def format_iban(value: str) -> str:
    """Return the IBAN grouped in blocks of four. Raises ValueError."""
    if not is_valid_iban(value):
        raise ValueError(f"Invalid Pakistani IBAN: {value!r}")
    iban = _compact(value)
    return " ".join(iban[i : i + 4] for i in range(0, len(iban), 4))


@dataclass(frozen=True)
class IbanInfo:
    formatted: str
    bank_code: str
    account_number: str


def parse_iban(value: str) -> IbanInfo:
    """Parse a Pakistani IBAN into bank code and account number."""
    formatted = format_iban(value)
    iban = _compact(value)
    return IbanInfo(
        formatted=formatted, bank_code=iban[4:8], account_number=iban[8:]
    )

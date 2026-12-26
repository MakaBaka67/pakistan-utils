"""Pakistani mobile number validation, normalization, and network detection.

Mobile numbers are 11 digits locally (``03XX-XXXXXXX``) or ``+92 3XX XXXXXXX``
internationally. The prefix identifies the network the number was originally
issued on; because of Mobile Number Portability (MNP) the current network
may differ.

Prefix allocation (PTA National Numbering Plan):
    030x, 032x  Jazz (032x was Warid)
    031x        Zong
    0330-0338   Ufone
    0339        Onic (PTML digital brand)
    034x        Telenor
    0355        SCOM (AJK / Gilgit-Baltistan)
    0370, 0371  Zong
"""

from __future__ import annotations

import re
from dataclasses import dataclass

_NETWORKS: dict[str, str] = {}
for _p in range(300, 310):
    _NETWORKS[f"0{_p}"] = "Jazz"
for _p in range(320, 330):
    _NETWORKS[f"0{_p}"] = "Jazz"
for _p in range(310, 320):
    _NETWORKS[f"0{_p}"] = "Zong"
for _p in range(330, 339):
    _NETWORKS[f"0{_p}"] = "Ufone"
_NETWORKS["0339"] = "Onic"
for _p in range(340, 350):
    _NETWORKS[f"0{_p}"] = "Telenor"
_NETWORKS["0355"] = "SCOM"
_NETWORKS["0370"] = "Zong"
_NETWORKS["0371"] = "Zong"


def _local_digits(value: str) -> str | None:
    """Normalize any common written form to 11 local digits, or None."""
    if not isinstance(value, str):
        return None
    s = re.sub(r"[\s\-()]", "", value.strip())
    if s.startswith("+92"):
        s = "0" + s[3:]
    elif s.startswith("0092"):
        s = "0" + s[4:]
    elif s.startswith("92") and len(s) == 12:
        s = "0" + s[2:]
    if re.fullmatch(r"03\d{9}", s):
        return s
    return None


def is_valid_mobile(value: str) -> bool:
    """Return True if *value* is a valid Pakistani mobile number format."""
    digits = _local_digits(value)
    return digits is not None and digits[:4] in _NETWORKS


def normalize_mobile(value: str, style: str = "e164") -> str:
    """Normalize a mobile number.

    Styles: ``e164`` (+923001234567), ``international`` (+92 300 1234567),
    ``local`` (0300-1234567). Raises ValueError for invalid input.
    """
    digits = _local_digits(value)
    if digits is None or digits[:4] not in _NETWORKS:
        raise ValueError(f"Invalid Pakistani mobile number: {value!r}")
    if style == "e164":
        return "+92" + digits[1:]
    if style == "international":
        return f"+92 {digits[1:4]} {digits[4:]}"
    if style == "local":
        return f"{digits[:4]}-{digits[4:]}"
    raise ValueError(f"Unknown style: {style!r}")


@dataclass(frozen=True)
class MobileInfo:
    e164: str
    local: str
    network: str  # network the number was originally issued on (pre-MNP)


def parse_mobile(value: str) -> MobileInfo:
    """Parse a mobile number into normalized forms and issuing network."""
    digits = _local_digits(value)
    if digits is None or digits[:4] not in _NETWORKS:
        raise ValueError(f"Invalid Pakistani mobile number: {value!r}")
    return MobileInfo(
        e164="+92" + digits[1:],
        local=f"{digits[:4]}-{digits[4:]}",
        network=_NETWORKS[digits[:4]],
    )

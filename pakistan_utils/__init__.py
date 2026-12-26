"""Pakistan Utils — validators and formatters for building apps for Pakistan.

Dependency-free helpers for CNIC numbers, mobile numbers, IBANs, postal
codes, vehicle plates, and PKR currency formatting.
"""

from .cnic import CnicInfo, format_cnic, is_valid_cnic, parse_cnic
from .currency import amount_to_words, format_pkr
from .iban import IbanInfo, format_iban, is_valid_iban, parse_iban
from .misc import format_plate, is_valid_plate, is_valid_postal_code
from .phone import MobileInfo, is_valid_mobile, normalize_mobile, parse_mobile

__version__ = "0.1.0"

__all__ = [
    "CnicInfo",
    "IbanInfo",
    "MobileInfo",
    "amount_to_words",
    "format_cnic",
    "format_iban",
    "format_pkr",
    "format_plate",
    "is_valid_cnic",
    "is_valid_iban",
    "is_valid_mobile",
    "is_valid_plate",
    "is_valid_postal_code",
    "normalize_mobile",
    "parse_cnic",
    "parse_iban",
    "parse_mobile",
]

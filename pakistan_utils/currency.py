"""Pakistani currency formatting: lakh/crore grouping and amount in words."""

from __future__ import annotations

_ONES = [
    "zero", "one", "two", "three", "four", "five", "six", "seven",
    "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen",
    "fifteen", "sixteen", "seventeen", "eighteen", "nineteen",
]
_TENS = [
    "", "", "twenty", "thirty", "forty", "fifty",
    "sixty", "seventy", "eighty", "ninety",
]


def format_pkr(amount: int | float, symbol: bool = True) -> str:
    """Format an amount with lakh/crore digit grouping.

    >>> format_pkr(100000)
    'PKR 1,00,000'
    >>> format_pkr(12345678, symbol=False)
    '1,23,45,678'
    """
    negative = amount < 0
    value = abs(amount)
    if isinstance(value, float) and not value.is_integer():
        whole, frac = f"{value:.2f}".split(".")
        suffix = f".{frac}"
    else:
        whole, suffix = str(int(value)), ""
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        parts.insert(0, head)
        grouped = ",".join(parts + [tail])
    else:
        grouped = whole
    result = grouped + suffix
    if negative:
        result = "-" + result
    return f"PKR {result}" if symbol else result


def _two_digits(n: int) -> str:
    if n < 20:
        return _ONES[n]
    tens, ones = divmod(n, 10)
    return _TENS[tens] + (f" {_ONES[ones]}" if ones else "")


def _three_digits(n: int) -> str:
    hundreds, rest = divmod(n, 100)
    parts = []
    if hundreds:
        parts.append(f"{_ONES[hundreds]} hundred")
    if rest:
        parts.append(_two_digits(rest))
    return " ".join(parts)


def amount_to_words(amount: int) -> str:
    """Convert an amount to English words in the lakh/crore system.

    >>> amount_to_words(150000)
    'one lakh fifty thousand'
    >>> amount_to_words(12345678)
    'one crore twenty three lakh forty five thousand six hundred seventy eight'
    """
    if not isinstance(amount, int) or isinstance(amount, bool):
        raise TypeError("amount must be an int")
    if amount < 0:
        return "minus " + amount_to_words(-amount)
    if amount == 0:
        return "zero"
    crore, rest = divmod(amount, 10_000_000)
    lakh, rest = divmod(rest, 100_000)
    thousand, rest = divmod(rest, 1_000)
    parts = []
    if crore:
        parts.append(f"{amount_to_words(crore)} crore")
    if lakh:
        parts.append(f"{_two_digits(lakh)} lakh")
    if thousand:
        parts.append(f"{_two_digits(thousand)} thousand")
    if rest:
        parts.append(_three_digits(rest))
    return " ".join(parts)

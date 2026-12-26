"""Tests use clearly fake example values only — no real personal data."""

import pytest

from pakistan_utils import (
    amount_to_words,
    format_cnic,
    format_iban,
    format_pkr,
    format_plate,
    is_valid_cnic,
    is_valid_iban,
    is_valid_mobile,
    is_valid_plate,
    is_valid_postal_code,
    normalize_mobile,
    parse_cnic,
    parse_iban,
    parse_mobile,
)

# --- CNIC ---

def test_cnic_valid_dashed_and_plain():
    assert is_valid_cnic("35202-1234567-1")
    assert is_valid_cnic("3520212345671")
    assert is_valid_cnic("35202 1234567 1")


def test_cnic_invalid():
    assert not is_valid_cnic("35202-123456-1")      # too short
    assert not is_valid_cnic("35202-12345678-1")    # too long
    assert not is_valid_cnic("35202-123456a-1")     # letter
    assert not is_valid_cnic("11111-1111111-1")     # all same digit
    assert not is_valid_cnic("")
    assert not is_valid_cnic(None)  # type: ignore[arg-type]


def test_cnic_format_and_gender():
    assert format_cnic("3520212345671") == "35202-1234567-1"
    assert parse_cnic("35202-1234567-1").gender == "male"    # odd
    assert parse_cnic("35202-1234567-2").gender == "female"  # even
    with pytest.raises(ValueError):
        format_cnic("123")


# --- Mobile ---

def test_mobile_valid_forms():
    for value in ["0300-1234567", "03001234567", "+92 300 1234567",
                  "+923001234567", "0092 300 1234567", "923001234567"]:
        assert is_valid_mobile(value), value


def test_mobile_invalid():
    assert not is_valid_mobile("0300-123456")     # too short
    assert not is_valid_mobile("0400-1234567")    # not a mobile prefix
    assert not is_valid_mobile("0399-1234567")    # unallocated prefix
    assert not is_valid_mobile("0300-12345678")   # too long
    assert not is_valid_mobile("")


def test_mobile_normalize_styles():
    assert normalize_mobile("0300-1234567") == "+923001234567"
    assert normalize_mobile("+923001234567", "local") == "0300-1234567"
    assert normalize_mobile("03001234567", "international") == "+92 300 1234567"
    with pytest.raises(ValueError):
        normalize_mobile("12345")


def test_mobile_network_detection():
    assert parse_mobile("0300-1234567").network == "Jazz"
    assert parse_mobile("0321-1234567").network == "Jazz"     # ex-Warid
    assert parse_mobile("0311-1234567").network == "Zong"
    assert parse_mobile("0370-1234567").network == "Zong"
    assert parse_mobile("0333-1234567").network == "Ufone"
    assert parse_mobile("0339-1234567").network == "Onic"
    assert parse_mobile("0345-1234567").network == "Telenor"
    assert parse_mobile("0355-1234567").network == "SCOM"


# --- IBAN ---

# Widely published example IBAN (Standard Chartered format example).
EXAMPLE_IBAN = "PK36SCBL0000001123456702"


def test_iban_valid():
    assert is_valid_iban(EXAMPLE_IBAN)
    assert is_valid_iban("PK36 SCBL 0000 0011 2345 6702")
    assert is_valid_iban(EXAMPLE_IBAN.lower())


def test_iban_invalid():
    assert not is_valid_iban("PK36SCBL0000001123456703")  # checksum fails
    assert not is_valid_iban("PK36SCBL000000112345670")   # too short
    assert not is_valid_iban("GB29NWBK60161331926819")    # not Pakistan
    assert not is_valid_iban("")


def test_iban_parse_and_format():
    info = parse_iban(EXAMPLE_IBAN)
    assert info.bank_code == "SCBL"
    assert info.account_number == "0000001123456702"
    assert format_iban(EXAMPLE_IBAN) == "PK36 SCBL 0000 0011 2345 6702"
    with pytest.raises(ValueError):
        parse_iban("PK00XXXX0000000000000000")


# --- Postal code & plates ---

def test_postal_code():
    assert is_valid_postal_code("54000")
    assert is_valid_postal_code("64200")
    assert not is_valid_postal_code("5400")
    assert not is_valid_postal_code("540000")
    assert not is_valid_postal_code("54A00")


def test_plate():
    assert is_valid_plate("LEA-1234")
    assert is_valid_plate("lea1234")
    assert is_valid_plate("ABC-123")
    assert is_valid_plate("AB-1234")
    assert not is_valid_plate("LEA-12")
    assert not is_valid_plate("1234-LEA")
    assert format_plate("lea1234") == "LEA-1234"
    with pytest.raises(ValueError):
        format_plate("nope!")


# --- Currency ---

def test_format_pkr_grouping():
    assert format_pkr(100) == "PKR 100"
    assert format_pkr(1000) == "PKR 1,000"
    assert format_pkr(100000) == "PKR 1,00,000"
    assert format_pkr(12345678, symbol=False) == "1,23,45,678"
    assert format_pkr(-50000) == "PKR -50,000"
    assert format_pkr(1500.50) == "PKR 1,500.50"


def test_amount_to_words():
    assert amount_to_words(0) == "zero"
    assert amount_to_words(999) == "nine hundred ninety nine"
    assert amount_to_words(1000) == "one thousand"
    assert amount_to_words(150000) == "one lakh fifty thousand"
    assert amount_to_words(10000000) == "one crore"
    assert amount_to_words(12345678) == (
        "one crore twenty three lakh forty five thousand "
        "six hundred seventy eight"
    )
    assert amount_to_words(-5) == "minus five"
    with pytest.raises(TypeError):
        amount_to_words(1.5)  # type: ignore[arg-type]

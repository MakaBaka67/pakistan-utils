"""Vercel serverless function: run the real ``pakistan_utils`` library.

POST /api/validate  {"cnic": "35202-1234567-1", "mobile": "0300-1234567",
                     "iban": "PK36SCBL0000001123456702", "postal": "54000",
                     "plate": "LEA-1234", "amount": 12345678}
GET  /api/validate?cnic=35202-1234567-1&amount=150000

All checks are structural (format/checksum) only — they do not verify
that a number was officially issued. The deployed bundle places the
``pakistan_utils`` package next to ``api/`` (see web-demo/README.md).
Locally, the package is found in the repo root, one level above
``web-demo/``.
"""

from __future__ import annotations

import json
import os
import sys
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

_here = os.path.dirname(os.path.abspath(__file__))
for _candidate in (
    os.path.dirname(_here),  # bundle root (Vercel) / web-demo (local)
    os.path.dirname(os.path.dirname(_here)),  # repo root (local)
    os.getcwd(),
):
    if _candidate not in sys.path:
        sys.path.insert(0, _candidate)

from pakistan_utils import (  # noqa: E402
    __version__,
    amount_to_words,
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


def _check(value, is_valid, parse) -> dict:
    result = {"input": value, "valid": bool(is_valid(value))}
    if result["valid"]:
        result.update(parse(value))
    return result


def validate(payload: dict) -> dict:
    """Validate whichever fields were supplied, using the library."""
    results: dict = {}

    if payload.get("cnic") not in (None, ""):
        results["cnic"] = _check(
            str(payload["cnic"]),
            is_valid_cnic,
            lambda v: asdict(parse_cnic(v)),
        )
    if payload.get("mobile") not in (None, ""):
        results["mobile"] = _check(
            str(payload["mobile"]),
            is_valid_mobile,
            lambda v: {
                **asdict(parse_mobile(v)),
                "international": normalize_mobile(v, style="international"),
            },
        )
    if payload.get("iban") not in (None, ""):
        results["iban"] = _check(
            str(payload["iban"]),
            is_valid_iban,
            lambda v: asdict(parse_iban(v)),
        )
    if payload.get("postal") not in (None, ""):
        value = str(payload["postal"])
        results["postal"] = {"input": value, "valid": is_valid_postal_code(value)}
    if payload.get("plate") not in (None, ""):
        results["plate"] = _check(
            str(payload["plate"]),
            is_valid_plate,
            lambda v: {"formatted": format_plate(v)},
        )
    if payload.get("amount") not in (None, ""):
        raw = payload["amount"]
        try:
            amount = int(str(raw).replace(",", "").strip())
        except ValueError:
            results["amount"] = {"input": raw, "valid": False,
                                  "error": "Amount must be a whole number."}
        else:
            results["amount"] = {
                "input": amount,
                "valid": True,
                "format_pkr": format_pkr(amount),
                "format_pkr_no_symbol": format_pkr(amount, symbol=False),
                "amount_to_words": amount_to_words(amount),
            }

    return {
        "library": "pakistan-utils",
        "version": __version__,
        "note": "Structural validation only; not official verification.",
        "results": results,
    }


class handler(BaseHTTPRequestHandler):
    def _send_json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _handle(self, payload: dict) -> None:
        if not payload:
            self._send_json(
                {"error": "Provide at least one of: cnic, mobile, iban, "
                          "postal, plate, amount."},
                status=400,
            )
            return
        self._send_json(validate(payload))

    def do_GET(self) -> None:
        params = parse_qs(urlparse(self.path).query)
        self._handle({k: v[0] for k, v in params.items() if v})

    def do_POST(self) -> None:
        try:
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length) if length > 0 else b"{}"
            payload = json.loads(raw.decode("utf-8") or "{}")
        except (ValueError, UnicodeDecodeError):
            self._send_json({"error": "Request body must be JSON."}, status=400)
            return
        self._handle(payload if isinstance(payload, dict) else {})

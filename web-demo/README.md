# Pakistan Utils — Web Demo

Interactive demo that runs the actual `pakistan_utils` library code on
the server (Vercel Python serverless function), not a JavaScript port.
All checks are structural validation only (format and checksum), not
official verification that a number was issued. Example values in the UI
are fake.

- `index.html` — demo UI (CNIC, mobile/network, IBAN, postal code,
  vehicle plate, PKR amount)
- `api/validate.py` — `POST /api/validate` with any of
  `{"cnic", "mobile", "iban", "postal", "plate", "amount"}` (or the same
  fields as `GET` query parameters); returns validity plus the parsed /
  formatted values from the library.
- `vercel.json` — ensures the `pakistan_utils` package is bundled with
  the function.

## Deployment bundle

The deployed bundle root contains `index.html`, `vercel.json`, `api/`,
and a copy of the `pakistan_utils/` package taken from the repository
root at deploy time (the package is not duplicated in git, so the demo
always runs the library source of the deployed commit). To reproduce
locally, copy `../pakistan_utils` next to `api/` — or simply run the
handler from this directory, since it also looks for the package in the
repository root.

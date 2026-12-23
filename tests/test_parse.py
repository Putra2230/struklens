import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
from parse import extract_json, normalise, parse_amount, validate  # noqa: E402


class TestAmount(unittest.TestCase):
    def test_formats(self):
        cases = {12500: 12500, "12.500": 12500, "Rp12.500": 12500,
                 "12,500": 12500, "12.500,00": 12500, "1.250.000": 1250000,
                 "12.5rb": 12500, "285000": 285000, None: None,
                 "null": None, "abc": None, "": None}
        for raw, want in cases.items():
            self.assertEqual(parse_amount(raw), want, raw)


class TestExtract(unittest.TestCase):
    def test_prose_wrapped(self):
        text = 'Here is the receipt: {"store":"X","items":[],"total":5000} done'
        self.assertEqual(extract_json(text)["total"], 5000)

    def test_braces_in_strings(self):
        text = '{"store":"TOKO {BARU}","items":[],"total":1}'
        self.assertEqual(extract_json(text)["store"], "TOKO {BARU}")

    def test_garbage(self):
        self.assertIsNone(extract_json("no json here"))
        self.assertIsNone(extract_json(""))


class TestValidate(unittest.TestCase):
    def good(self):
        return normalise({"store": "MINIMARKET SEJAHTERA", "date": "2026-12-23",
                          "items": [{"name": "BERAS 5KG", "qty": 1,
                                     "unit_price": 74500, "amount": 74500},
                                    {"name": "SUSU UHT 1L", "qty": 3,
                                     "unit_price": "18.900", "amount": "56.700"}],
                          "subtotal": 131200, "tax": 0, "discount": None,
                          "total": 131200, "payment": "TUNAI"})

    def test_clean_reconciles(self):
        self.assertEqual(validate(self.good()), [])

    def test_mismatch_flagged(self):
        rec = self.good()
        rec["total"] = 999999
        flags = validate(rec)
        self.assertTrue(any("printed total" in f for f in flags), flags)

    def test_derived_amount(self):
        rec = normalise({"store": "X", "date": "2026-01-01",
                         "items": [{"name": "TAHU", "qty": 4,
                                    "unit_price": 2500, "amount": None}],
                         "total": 10000})
        self.assertEqual(validate(rec), [])
        self.assertEqual(rec["items"][0]["amount"], 10000)

    def test_unreadable_never_invented(self):
        rec = normalise({"store": None, "date": None, "items": [], "total": None})
        flags = validate(rec)
        self.assertGreaterEqual(len(flags), 3)


if __name__ == "__main__":
    unittest.main()


class TestRealRunRegressions(unittest.TestCase):
    """Verbatim failure modes from the 23 Dec 2026 baseline run."""

    def test_float_thousand_dots(self):
        self.assertEqual(parse_amount(18.0), 18000)
        self.assertEqual(parse_amount(2.5), 2500)
        self.assertEqual(parse_amount(111.0), 111000)
        self.assertEqual(parse_amount(0.0), 0)
        self.assertEqual(parse_amount(500), 500)

    def test_negative_discount_string(self):
        self.assertEqual(parse_amount("-5.000"), -5000)

    def test_payment_null_string(self):
        r = normalise({"store": "X", "items": [], "total": 1, "payment": "null"})
        self.assertIsNone(r["payment"])

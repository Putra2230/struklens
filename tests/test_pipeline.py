"""Pipeline test with a stubbed model transport.

NOTE: this verifies our parsing/validation plumbing only. Real VisionPsy2
outputs are recorded in RESULTS.md from actual llama.cpp runs — never
substituted with stub data.
"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
import model_client  # noqa: E402

ANSWER = json.dumps({
    "store": "TOKO BERKAH JAYA", "date": "2026-12-21",
    "items": [{"name": "GULA PASIR 1KG", "qty": 2, "unit_price": 17500, "amount": 35000},
              {"name": "TEPUNG TERIGU 1KG", "qty": 1, "unit_price": 13500, "amount": 13500},
              {"name": "MENTEGA 200G", "qty": 1, "unit_price": 28900, "amount": 28900},
              {"name": "KEJU CHEDDAR", "qty": 1, "unit_price": 32400, "amount": 32400},
              {"name": "SUSU KENTAL MANIS", "qty": 2, "unit_price": 11900, "amount": 23800}],
    "subtotal": 133600, "tax": None, "discount": -5000, "total": 128600,
    "payment": "QRIS"})


class TestPipeline(unittest.TestCase):
    def test_discount_sign_and_reconcile(self):
        model_client._chat = lambda *a, **k: ANSWER
        out = model_client.extract_receipt(b"fake-image")
        self.assertEqual(out["receipt"]["discount"], 5000)
        self.assertEqual(out["flags"], [])
        self.assertFalse(out["retried"])

    def test_retry_on_garbage(self):
        answers = iter(["I cannot read this", ANSWER])
        model_client._chat = lambda *a, **k: next(answers)
        out = model_client.extract_receipt(b"fake-image")
        self.assertTrue(out["retried"])
        self.assertEqual(out["receipt"]["total"], 128600)


if __name__ == "__main__":
    unittest.main()

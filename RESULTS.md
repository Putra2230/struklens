# Results — Track 01 · Everyday apps

> Baseline prototype run, 23 December 2026 (before the hackathon window;
> planning, testing VisionPsy2, datasets and prototypes may start early).
> These three examples will be re-run during 11–17 January 2027 together
> with the meaningful in-window improvement (see `docs/IN-WINDOW-PLAN.md`).
> Every model answer below is verbatim from the local run — nothing is
> invented or cleaned up.

**Setup:** Linux cloud VM, 4 CPU cores, no GPU. Model
`qvac/VisionPsy2-850M-GGUF` `VisionPsy2-850M-q4_0.gguf` (479 MB) +
`mmproj-VisionPsy2-850M-q8.gguf` (109 MB), llama.cpp `llama-server`
built from source (CPU, Release), temperature 0, prompt in
`app/prompt.py`, image before text. Latency ~38–46 s per receipt on
this VM (shared CPU); a phone-class device is the target, not measured
here.

Ground truth: `samples/ground-truth.json` (fictional receipts generated
by `tools/make_receipts.py`).

## Iteration log (honest)

- **Run 1:** the model read every item, price and total correctly on all
  three receipts, but wrote Indonesian thousand dots despite the prompt
  ("74.500" as strings; `18.000` / `2.500` as JSON numbers, which parse
  as 18.0 / 2.5), a negative discount string `"-5.000"`, and payment as
  the string `"null"`. The arithmetic validator correctly flagged the
  warung and blurry receipts instead of saving wrong numbers.
- **Fix:** parser now rescales float amounts under 1000 as thousands,
  accepts signed amount strings, and treats `"null"` payment as missing;
  prompt now gives an explicit example (write 285000, never 285.000).
  Three regression tests added (13 tests total, all passing).
- **Run 2 (below):** identical raw model answers; all three receipts
  reconcile with zero flags and zero human corrections to any number.
  One field still needs a human: payment method on Example 3.

## Example 1 — Minimarket, clean (`samples/receipt-clean.png`)

- Expected: store MINIMARKET SEJAHTERA, 6 items, total Rp285.000.
- Model answer (verbatim):

```json
{
  "store": "MINIMARKET SEJAHTERA",
  "date": "23/12/2026",
  "items": [
    {
      "name": "BERAS PREMIUM 5KG",
      "qty": "1",
      "unit_price": "74.500",
      "amount": "74.500"
    },
    {
      "name": "MINYAK GORENG 2L",
      "qty": "2",
      "unit_price": "42.500",
      "amount": "85.000"
    },
    {
      "name": "TELUR AYAM 1KG",
      "qty": "1",
      "unit_price": "28.900",
      "amount": "28.900"
    },
    {
      "name": "SUSU UHT 1L",
      "qty": "3",
      "unit_price": "18.900",
      "amount": "56.700"
    },
    {
      "name": "ROTI TAWAR",
      "qty": "1",
      "unit_price": "16.500",
      "amount": "16.500"
    },
    {
      "name": "KOPI BUBUK 200G",
      "qty": "1",
      "unit_price": "23.400",
      "amount": "23.400"
    }
  ],
  "subtotal": "285.000",
  "tax": "0",
  "discount": "0",
  "total": "285.000",
  "payment": null
}
```

- Final result: 6/6 items, quantities, unit prices and amounts exact;
  total Rp285.000; no flags; no corrections. Latency 42.44 s.

## Example 2 — Warung, faded thermal print (`samples/receipt-warung.png`)

- Expected: store WARUNG BU TINI, 6 items, total Rp111.000.
- Model answer (verbatim):

```json
{
  "store": "WARUNG BU TINI",
  "date": "22/12/2026",
  "items": [
    {
      "name": "CABE MERAH 250G",
      "qty": 1,
      "unit_price": 18.000,
      "amount": 18.000
    },
    {
      "name": "BAWANG MERAH 500G",
      "qty": 1,
      "unit_price": 21.000,
      "amount": 21.000
    },
    {
      "name": "TOMAT 1KG",
      "qty": 1,
      "unit_price": 12.000,
      "amount": 12.000
    },
    {
      "name": "AYAM POTONG 1EKOR",
      "qty": 1,
      "unit_price": 38.000,
      "amount": 38.000
    },
    {
      "name": "TAHU PUTIH",
      "qty": 4,
      "unit_price": 2.500,
      "amount": 10.000
    },
    {
      "name": "TEMPE",
      "qty": 2,
      "unit_price": 6.000,
      "amount": 12.000
    }
  ],
  "subtotal": 111.000,
  "tax": 0,
  "discount": 0,
  "total": 111.000,
  "payment": null
}
```

- Final result: 6/6 items exact; total Rp111.000; no flags after the
  float-thousand parser fix; no corrections. Latency 38.29 s.

## Example 3 — Tricky: blurry, rotated, shadow band (`samples/receipt-blurry.png`)

- Expected: store TOKO BERKAH JAYA, 5 items, subtotal Rp133.600,
  discount Rp5.000, total Rp128.600, paid by QRIS.
- Model answer (verbatim):

```json
{
  "store": "TOKO BERKAH JAYA",
  "date": "21/12/2026",
  "items": [
    {
      "name": "GULA PASIR 1KG",
      "qty": "2",
      "unit_price": "17.500",
      "amount": "35.000"
    },
    {
      "name": "TEPUNG TERIGU 1KG",
      "qty": "1",
      "unit_price": "13.500",
      "amount": "13.500"
    },
    {
      "name": "MENTEGA 200G",
      "qty": "1",
      "unit_price": "28.900",
      "amount": "28.900"
    },
    {
      "name": "KEJU CHEDDAR",
      "qty": "1",
      "unit_price": "32.400",
      "amount": "32.400"
    },
    {
      "name": "SUSU KENTAL MANIS",
      "qty": "2",
      "unit_price": "11.900",
      "amount": "23.800"
    }
  ],
  "subtotal": "133.600",
  "tax": "0",
  "discount": "-5.000",
  "total": "128.600",
  "payment": "null"
}
```

- Final result: 5/5 items exact, subtotal/discount/total exact, no
  arithmetic flags. **Correction needed:** payment came back as the
  string `"null"` instead of QRIS — the one field a human must fill in.
  Date is returned as DD/MM/YYYY, not the requested ISO format (kept
  as printed; harmless for a ledger). Latency 42.87 s.
- What we'd like Research to improve: instruction-following on number
  formatting (thousand separators appear despite an explicit rule and
  example) and small footer fields like payment method, which the
  model drops even when the item table is read perfectly.

## Score vs ground truth (run 2)

| Example | Items exact | Total exact | Flags | Human corrections |
|---|---|---|---|---|
| 1 clean | 6/6 | yes | 0 | 0 |
| 2 warung faded | 6/6 | yes | 0 | 0 |
| 3 blurry/rotated/shadow | 5/5 | yes | 0 | 1 (payment: QRIS) |

## What might still go wrong

- Handwritten receipts (common at small warungs) are out of scope.
- Very long receipts may exceed comfortable image resolution; a
  crop-and-stitch pass is the planned in-window improvement.
- Similar-looking digits (3/8, 1/7) on damaged thermal paper can pass
  the arithmetic check only if two errors cancel — rare, but the raw
  answer stays visible for audit.
- Samples are synthetic; real photographed receipts (glare, folds,
  mixed fonts) will be harder and are part of the in-window re-run.

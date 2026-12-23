"""Prompt sent to VisionPsy2 (image first, enable_thinking=False per model card)."""

PROMPT = """Read this shopping receipt photo and extract its data.
Reply with ONLY a JSON object, no other text, in exactly this shape:
{"store": string or null, "date": "YYYY-MM-DD" or null,
 "items": [{"name": string, "qty": number, "unit_price": number or null, "amount": number or null}],
 "subtotal": number or null, "tax": number or null, "discount": number or null,
 "total": number or null, "payment": string or null}
Rules:
- Amounts are plain numbers in rupiah, no thousand separators, no "Rp": write 285000, never 285.000.
- Copy item names exactly as printed, including abbreviations.
- qty is how many of that item were bought; amount is the line total.
- If a value is blurry or cut off, use null. Never guess a number.
- Do not include change (kembalian) or cash tendered as an item."""

RETRY_PROMPT = """Your previous answer was not valid JSON. Look at the receipt again and
reply with ONLY the JSON object described before, nothing else. Use null for
anything you cannot read. Do not guess numbers."""

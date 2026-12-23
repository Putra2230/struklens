"""Robust parsing of VisionPsy2 receipt answers.

The model is asked for strict JSON, but an 850M edge model will sometimes
wrap it in prose, use Indonesian thousand separators (12.500), currency
prefixes (Rp), or decimal commas. This module normalises all of that into
one schema and never invents values: anything unreadable stays None and is
flagged for human correction.
"""
import json
import re

SCHEMA_KEYS = ("store", "date", "items", "subtotal", "tax", "discount", "total", "payment")


def parse_amount(value):
    """Parse an amount in Indonesian or international formatting -> int|None.

    Examples: 12500, "12.500", "Rp12.500", "12,500", "12.500,00", "12.5rb".
    Amounts on Indonesian receipts are whole rupiah; decimals are dropped
    only when they are exactly ,00 / .00.
    """
    if value is None:
        return None
    if isinstance(value, float) and value != 0 and abs(value) < 1000:
        # Real run 23 Dec 2026: model wrote Indonesian thousand dots as
        # JSON numbers (18.000 -> 18.0, 2.500 -> 2.5). A float amount
        # under 1000 on a rupiah receipt is thousands, not rupiah.
        return int(round(value * 1000))
    if isinstance(value, (int, float)):
        return int(round(value))
    s = str(value).strip().lower()
    sign = -1 if s.startswith("-") else 1
    s = s.lstrip("+-").strip()
    if not s or s in ("null", "none", "-", "?"):
        return None
    mult = 1
    if s.endswith("rb") or s.endswith("ribu"):
        mult = 1000
        s = re.sub(r"(rb|ribu)$", "", s).strip()
    s = re.sub(r"^(rp|idr|\$)\s*", "", s)
    s = s.replace(" ", "")
    if not re.fullmatch(r"[0-9][0-9.,]*", s):
        return None
    # Drop a trailing ,00 or .00 (whole-rupiah receipts)
    s = re.sub(r"[.,]00$", "", s)
    if "," in s and "." in s:
        # 12.500,50 (id) or 12,500.50 (en): last separator is decimal
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "," in s:
        parts = s.split(",")
        s = "".join(parts) if all(len(p) == 3 for p in parts[1:]) else s.replace(",", ".")
    elif "." in s:
        parts = s.split(".")
        if all(len(p) == 3 for p in parts[1:]):
            s = "".join(parts)  # thousand separators
    try:
        return sign * int(round(float(s) * mult))
    except ValueError:
        return None


def extract_json(text):
    """Find the first balanced {...} object in model output."""
    if not text:
        return None
    start = text.find("{")
    while start != -1:
        depth = 0
        in_str = False
        esc = False
        for i in range(start, len(text)):
            c = text[i]
            if in_str:
                if esc:
                    esc = False
                elif c == "\\":
                    esc = True
                elif c == '"':
                    in_str = False
            elif c == '"':
                in_str = True
            elif c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    try:
                        return json.loads(text[start:i + 1])
                    except json.JSONDecodeError:
                        break
        start = text.find("{", start + 1)
    return None


def normalise(raw):
    """Normalise a raw model dict into the StrukLens schema."""
    if not isinstance(raw, dict):
        return None
    items = []
    for it in raw.get("items") or []:
        if not isinstance(it, dict):
            continue
        name = str(it.get("name") or "").strip()
        if not name:
            continue
        qty = it.get("qty", 1)
        try:
            qty = float(str(qty).replace(",", "."))
            qty = int(qty) if qty == int(qty) else qty
        except (TypeError, ValueError):
            qty = 1
        items.append({
            "name": name,
            "qty": qty,
            "unit_price": parse_amount(it.get("unit_price", it.get("price"))),
            "amount": parse_amount(it.get("amount", it.get("total"))),
        })
    return {
        "store": (str(raw["store"]).strip() if raw.get("store") else None),
        "date": (str(raw["date"]).strip() if raw.get("date") else None),
        "items": items,
        "subtotal": parse_amount(raw.get("subtotal")),
        "tax": parse_amount(raw.get("tax")),
        # Receipts print discounts as -5.000; schema stores them positive.
        "discount": (abs(parse_amount(raw.get("discount")))
                     if parse_amount(raw.get("discount")) is not None else None),
        "total": parse_amount(raw.get("total")),
        "payment": (str(raw["payment"]).strip()
                    if raw.get("payment") and str(raw["payment"]).strip().lower()
                    not in ("null", "none", "-") else None),
    }


def validate(receipt):
    """Arithmetic cross-checks. Returns list of human-readable flags.

    This is the safety net that makes an 850M model usable for money:
    every number the model produced must reconcile, or the UI asks the
    human to correct it instead of silently saving a wrong ledger entry.
    """
    flags = []
    if receipt is None:
        return ["Model answer could not be parsed as JSON"]
    items = receipt["items"]
    if not items:
        flags.append("No items detected")
    line_sum = 0
    for it in items:
        if it["amount"] is None and it["unit_price"] is not None:
            it["amount"] = int(round(it["qty"] * it["unit_price"]))
            it["derived"] = True
        if it["amount"] is None:
            flags.append(f"Amount unreadable: {it['name']}")
        else:
            line_sum += it["amount"]
            if it["unit_price"] is not None:
                expected = int(round(it["qty"] * it["unit_price"]))
                if expected != it["amount"]:
                    flags.append(
                        f"{it['name']}: qty x unit price = {expected:,}, "
                        f"but amount reads {it['amount']:,}")
    total = receipt["total"]
    if total is None:
        flags.append("Total unreadable")
    else:
        expected = line_sum + (receipt["tax"] or 0) - (receipt["discount"] or 0)
        if items and expected != total:
            flags.append(
                f"Items + tax - discount = {expected:,}, "
                f"but printed total reads {total:,} (difference {total - expected:+,})")
    if receipt["subtotal"] is not None and items and receipt["subtotal"] != line_sum:
        flags.append(f"Subtotal reads {receipt['subtotal']:,}, items sum to {line_sum:,}")
    if not receipt["store"]:
        flags.append("Store name unreadable")
    if not receipt["date"]:
        flags.append("Date unreadable")
    return flags

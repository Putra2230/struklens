"""Generate fictional sample receipts (no real personal data).

Three cases required by the Everyday-apps track:
1. clean minimarket receipt
2. faded warung receipt (thermal print, low contrast)
3. tricky: blurry, rotated, crumpled-looking, partly shadowed

Ground truth for each is written to samples/ground-truth.json so RESULTS.md
can compare expected vs model answer honestly.
"""
import json
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "samples")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def rp(n):
    return f"{n:,}".replace(",", ".")


def render(store, addr, date, lines, totals, footer, width=640, ink=(20, 20, 20),
           bg=(252, 252, 248)):
    f = ImageFont.truetype(FONT, 21)
    fb = ImageFont.truetype(FONTB, 25)
    rows = 6 + len(lines) * 2 + len(totals) + 4
    img = Image.new("RGB", (width, rows * 27 + 30), bg)
    d = ImageDraw.Draw(img)
    y = 18
    def center(text, font=fb):
        nonlocal y
        w = d.textlength(text, font=font)
        d.text(((width - w) / 2, y), text, font=font, fill=ink)
        y += 32
    def line(left, right="", font=f):
        nonlocal y
        d.text((28, y), left, font=font, fill=ink)
        if right:
            d.text((width - 28 - d.textlength(right, font=font), y), right,
                   font=font, fill=ink)
        y += 27
    def rule():
        nonlocal y
        d.text((28, y), "-" * 44, font=f, fill=ink)
        y += 27
    center(store)
    center(addr, f)
    line(date, "No. 0042")
    rule()
    for name, qty, unit in lines:
        line(name)
        line(f"  {qty} x {rp(unit)}", rp(qty * unit))
    rule()
    for label, val in totals:
        line(label, rp(val), fb if label == "TOTAL" else f)
    rule()
    for t in footer:
        center(t, f)
    return img


CLEAN = dict(
    store="MINIMARKET SEJAHTERA", addr="Jl. Melati No. 8, Bandung",
    date="23/12/2026 19:42",
    lines=[("BERAS PREMIUM 5KG", 1, 74500), ("MINYAK GORENG 2L", 2, 42500),
           ("TELUR AYAM 1KG", 1, 28900), ("SUSU UHT 1L", 3, 18900),
           ("ROTI TAWAR", 1, 16500), ("KOPI BUBUK 200G", 1, 23400)],
    totals=[("SUBTOTAL", 285000), ("PPN 11%", 0), ("TOTAL", 285000),
            ("TUNAI", 300000), ("KEMBALI", 15000)],
    footer=["Terima kasih", "Barang yang sudah dibeli", "tidak dapat ditukar"],
)
WARUNG = dict(
    store="WARUNG BU TINI", addr="Pasar Cileunyi Blok B-12",
    date="22/12/2026 07:15",
    lines=[("CABE MERAH 250G", 1, 18000), ("BAWANG MERAH 500G", 1, 21000),
           ("TOMAT 1KG", 1, 12000), ("AYAM POTONG 1EKOR", 1, 38000),
           ("TAHU PUTIH", 4, 2500), ("TEMPE", 2, 6000)],
    totals=[("TOTAL", 111000), ("TUNAI", 111000)],
    footer=["Matur nuwun"],
)
TRICKY = dict(
    store="TOKO BERKAH JAYA", addr="Jl. Raya Cibiru KM 4",
    date="21/12/2026 16:03",
    lines=[("GULA PASIR 1KG", 2, 17500), ("TEPUNG TERIGU 1KG", 1, 13500),
           ("MENTEGA 200G", 1, 28900), ("KEJU CHEDDAR", 1, 32400),
           ("SUSU KENTAL MANIS", 2, 11900)],
    totals=[("SUBTOTAL", 133600), ("DISKON", -5000), ("TOTAL", 128600),
            ("QRIS", 128600)],
    footer=["Terima kasih sudah belanja"],
)


def degrade(img, seed=7):
    """Blur + rotate + shadow band + noise: the tricky case."""
    random.seed(seed)
    img = img.rotate(3.2, expand=True, fillcolor=(210, 208, 200))
    img = img.filter(ImageFilter.GaussianBlur(1.6))
    px = img.load()
    w, h = img.size
    for y in range(h):
        shade = 0.72 if int(h * 0.38) < y < int(h * 0.55) else 1.0
        for x in range(w):
            r, g, b = px[x, y]
            n = random.randint(-14, 14)
            px[x, y] = tuple(max(0, min(255, int(c * shade) + n)) for c in (r, g, b))
    return img


def truth(spec):
    items = [{"name": n, "qty": q, "unit_price": u, "amount": q * u}
             for n, q, u in spec["lines"]]
    total = dict(spec["totals"])["TOTAL"]
    return {"store": spec["store"], "items": items, "total": total}


def main():
    os.makedirs(OUT, exist_ok=True)
    render(**CLEAN).save(os.path.join(OUT, "receipt-clean.png"))
    faded = render(**WARUNG, ink=(120, 118, 112), bg=(246, 243, 235))
    faded.save(os.path.join(OUT, "receipt-warung.png"))
    degrade(render(**TRICKY)).save(os.path.join(OUT, "receipt-blurry.png"))
    gt = {"receipt-clean.png": truth(CLEAN), "receipt-warung.png": truth(WARUNG),
          "receipt-blurry.png": truth(TRICKY)}
    with open(os.path.join(OUT, "ground-truth.json"), "w") as f:
        json.dump(gt, f, indent=2, ensure_ascii=False)
    print("wrote 3 receipts + ground-truth.json to", OUT)


if __name__ == "__main__":
    main()

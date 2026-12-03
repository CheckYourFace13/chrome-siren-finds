#!/usr/bin/env python3
"""Add or update a Chrome Siren Finds product, then rebuild the page.

Example (after the Dec 4 medicube post goes live):

  python3 add_product.py \
    --name "medicube Zero Pore Pads" \
    --note "Swipe one on and skin looks smoother." \
    --price "$13.23" \
    --asin B09V7Z4TJG \
    --image /workspace/chrome-siren/growth/c16-medicube-pads/cover.jpg \
    --posted 2026-12-04

Pass --publish after the GitHub repo is connected to rebuild and push in one step.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parent
PRODUCTS_PATH = ROOT / "products.json"
IMAGES = ROOT / "images"
AFFILIATE_TAG = "chromesiren-20"
ASIN_RE = re.compile(r"^[A-Z0-9]{10}$", re.I)
ASIN_IN_URL = re.compile(r"/dp/([A-Z0-9]{10})", re.I)
ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def die(msg: str, code: int = 1) -> None:
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(code)


def slugify(name: str) -> str:
    s = name.lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    s = re.sub(r"-{2,}", "-", s).strip("-")
    return s[:80] or die("could not build an id from the name")


def extract_asin(value: str) -> str:
    value = value.strip()
    if ASIN_RE.match(value):
        return value.upper()
    m = ASIN_IN_URL.search(value)
    if m:
        return m.group(1).upper()
    die(f"could not find a 10-character ASIN in {value!r}")


def optimize_image(src: Path, dest_stem: Path, crop_top: float) -> tuple[str, str]:
    im = Image.open(src).convert("RGB")
    w, h = im.size
    target_ratio = 4 / 5
    if h / w > target_ratio + 0.02:
        crop_h = int(w / target_ratio)
        extra = h - crop_h
        top = int(extra * crop_top)
        top = max(0, min(top, extra))
        im = im.crop((0, top, w, top + crop_h))
        w, h = im.size
    max_w = 900
    if w > max_w:
        h = int(h * (max_w / w))
        w = max_w
        im = im.resize((w, h), Image.Resampling.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.04)
    im = ImageEnhance.Color(im).enhance(1.05)
    jpg = dest_stem.with_suffix(".jpg")
    webp = dest_stem.with_suffix(".webp")
    im.save(jpg, "JPEG", quality=82, optimize=True, progressive=True)
    im.save(webp, "WEBP", quality=80, method=6)
    return (
        str(jpg.relative_to(ROOT)).replace("\\", "/"),
        str(webp.relative_to(ROOT)).replace("\\", "/"),
    )


def main() -> None:
    p = argparse.ArgumentParser(description="Add a product to Chrome Siren Finds and rebuild.")
    p.add_argument("--name", required=True, help="Product name as shown on the page")
    p.add_argument("--note", required=True, help="One-line note under the name")
    p.add_argument("--price", required=True, help='Price last checked, including $, e.g. "$13.99"')
    p.add_argument("--asin", required=True, help="Amazon ASIN or any amazon.com/dp/ASIN URL")
    p.add_argument("--image", required=True, type=Path, help="Cover image (or another product photo)")
    p.add_argument("--posted", default=date.today().isoformat(), help="Posted date YYYY-MM-DD (default: today)")
    p.add_argument("--price-checked", dest="price_checked", default=None, help="Price-check date YYYY-MM-DD (default: --posted)")
    p.add_argument("--id", default=None, help="URL-safe slug (default: from the name)")
    p.add_argument("--crop-top", type=float, default=0.16, help="Where to start a 4:5 crop on a tall cover, 0=top, 1=bottom (default 0.16)")
    p.add_argument("--publish", action="store_true", help="Rebuild and run publish.sh")
    args = p.parse_args()

    try:
        date.fromisoformat(args.posted)
    except ValueError:
        die("--posted must be YYYY-MM-DD")
    price_checked = args.price_checked or args.posted
    try:
        date.fromisoformat(price_checked)
    except ValueError:
        die("--price-checked must be YYYY-MM-DD")

    asin = extract_asin(args.asin)
    if not args.image.is_file():
        die(f"image not found: {args.image}")

    pid = args.id or slugify(args.name)
    if not ID_RE.match(pid):
        die(f"invalid id {pid!r}; use lowercase letters, numbers, and hyphens")

    price = args.price.strip()
    if not price.startswith("$"):
        price = "$" + price

    data = json.loads(PRODUCTS_PATH.read_text(encoding="utf-8"))
    if data.get("site", {}).get("affiliate_tag") != AFFILIATE_TAG:
        die(f"site.affiliate_tag must stay {AFFILIATE_TAG}")

    IMAGES.mkdir(exist_ok=True)
    image, image_webp = optimize_image(args.image, IMAGES / pid, args.crop_top)

    entry = {
        "id": pid,
        "name": args.name.strip(),
        "note": args.note.strip(),
        "price": price,
        "price_checked": price_checked,
        "asin": asin,
        "image": image,
        "image_webp": image_webp,
        "posted": args.posted,
    }

    products = data.setdefault("products", [])
    existing = next((i for i, item in enumerate(products) if item.get("id") == pid or item.get("asin") == asin), None)
    if existing is None:
        products.insert(0, entry)
        action = "added"
    else:
        products[existing] = entry
        action = "updated"
    products.sort(key=lambda item: item.get("posted") or "", reverse=True)
    PRODUCTS_PATH.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"{action} {pid} → https://www.amazon.com/dp/{asin}?tag={AFFILIATE_TAG}")

    subprocess.check_call([sys.executable, str(ROOT / "build.py")], cwd=ROOT)
    if args.publish:
        publish = ROOT / "publish.sh"
        subprocess.check_call(["bash", str(publish)], cwd=ROOT)


if __name__ == "__main__":
    main()

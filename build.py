#!/usr/bin/env python3
"""Build the Chrome Siren Finds static site from products.json."""

from __future__ import annotations

import json
import re
import sys
from datetime import date
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PRODUCTS_PATH = ROOT / "products.json"
AFFILIATE_TAG = "chromesiren-20"
ASIN_RE = re.compile(r"^[A-Z0-9]{10}$")

MONTHS = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]


def die(msg: str, code: int = 1) -> None:
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(code)


def format_date(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{MONTHS[d.month - 1]} {d.day}, {d.year}"


def amazon_url(asin: str) -> str:
    asin = asin.strip().upper()
    if not ASIN_RE.match(asin):
        die(f"invalid ASIN: {asin!r}")
    return f"https://www.amazon.com/dp/{asin}?tag={AFFILIATE_TAG}"


def assert_safe_url(url: str) -> None:
    if f"tag={AFFILIATE_TAG}" not in url:
        die(f"Amazon link is missing tag={AFFILIATE_TAG}: {url}")
    tags = re.findall(r"[?&]tag=([^&]+)", url)
    if any(t != AFFILIATE_TAG for t in tags):
        die(f"Amazon link has a tag other than {AFFILIATE_TAG}: {url}")


def load_catalog() -> dict:
    data = json.loads(PRODUCTS_PATH.read_text(encoding="utf-8"))
    site = data.get("site") or {}
    if site.get("affiliate_tag") != AFFILIATE_TAG:
        die(f"site.affiliate_tag must be {AFFILIATE_TAG}")
    products = list(data.get("products") or [])
    if not products:
        die("products.json has no products")
    products.sort(key=lambda p: p.get("posted") or "", reverse=True)
    for p in products:
        if not p.get("name") or not p.get("asin"):
            die(f"product is missing name or asin: {p!r}")
        p["url"] = amazon_url(p["asin"])
        assert_safe_url(p["url"])
        img = ROOT / p["image"]
        if not img.is_file():
            die(f"missing image for {p['id']}: {img}")
        webp = p.get("image_webp")
        if webp and not (ROOT / webp).is_file():
            p["image_webp"] = None
    return {"site": site, "products": products}


def product_card(product: dict, index: int) -> str:
    url = escape(product["url"], quote=True)
    name = escape(product["name"])
    note = escape(product["note"])
    price = escape(product["price"])
    checked = format_date(product["price_checked"])
    img = escape(product["image"], quote=True)
    alt = escape(f"{product['name']} — Chrome Siren cover")
    eager = index == 0
    loading = "eager" if eager else "lazy"
    fetch = ' fetchpriority="high"' if eager else ""
    img_tag = (
        f'<img src="{img}" alt="{alt}" width="900" height="1125" '
        f'loading="{loading}" decoding="async"{fetch}>'
    )
    webp = product.get("image_webp")
    if webp:
        src = escape(webp, quote=True)
        picture = f'<picture><source type="image/webp" srcset="{src}">{img_tag}</picture>'
    else:
        picture = img_tag
    return f"""
    <article class="card">
      <a class="card-media" href="{url}" rel="nofollow sponsored noopener" target="_blank">
        {picture}
      </a>
      <div class="card-body">
        <h2>{name}</h2>
        <p class="note">{note}</p>
        <p class="price-row">
          <span class="price">{price}</span>
          <span class="price-note">Last checked {checked} (America/Chicago). Price may change.</span>
        </p>
        <a class="btn" href="{url}" rel="nofollow sponsored noopener" target="_blank">Shop on Amazon</a>
      </div>
    </article>"""


CSS = """
:root {
  --bg: #0b0709;
  --pink: #ff7eb3;
  --pink-hot: #ff4d94;
  --pink-soft: #f4b6d2;
  --chrome: #f3eef2;
  --muted: #a18993;
  --line: rgba(255, 190, 210, 0.16);
  --display: "Cinzel", "Times New Roman", serif;
  --script: "Playfair Display", Georgia, serif;
  --ui: "Outfit", system-ui, sans-serif;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
html { -webkit-text-size-adjust: 100%; }
body {
  min-height: 100vh;
  font-family: var(--ui);
  color: var(--chrome);
  background:
    radial-gradient(1200px 700px at 50% -10%, rgba(180, 40, 90, 0.35), transparent 60%),
    radial-gradient(800px 500px at 100% 10%, rgba(90, 40, 80, 0.35), transparent 55%),
    radial-gradient(700px 600px at 0% 80%, rgba(120, 30, 70, 0.2), transparent 50%),
    var(--bg);
  line-height: 1.5;
}
img { max-width: 100%; height: auto; display: block; }
a { color: inherit; }
.wrap {
  width: min(430px, calc(100% - 32px));
  margin: 0 auto;
  padding: 28px 0 56px;
}
header { text-align: center; padding: 8px 0 28px; }
.mark {
  font-family: var(--display);
  font-weight: 600;
  letter-spacing: 0.22em;
  font-size: 0.72rem;
  color: #f0e4ea;
  text-transform: uppercase;
}
h1 {
  font-family: var(--script);
  font-weight: 500;
  font-style: italic;
  font-size: clamp(2.6rem, 12vw, 3.4rem);
  line-height: 1;
  color: var(--pink);
  margin: 6px 0 10px;
}
.tagline {
  color: #d7c6ce;
  font-weight: 400;
  font-size: 1rem;
}
.chars {
  margin-top: 6px;
  color: var(--muted);
  font-size: 0.82rem;
  letter-spacing: 0.02em;
}
.socials {
  display: flex;
  justify-content: center;
  gap: 10px;
  margin-top: 16px;
}
.chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  border: 1px solid var(--line);
  border-radius: 999px;
  background: rgba(255,255,255,0.04);
  color: #eadde3;
  font-size: 0.82rem;
  font-weight: 500;
  text-decoration: none;
}
.chip:hover, .chip:focus-visible { border-color: var(--pink-soft); color: #fff; }
.rule {
  height: 1px;
  border: 0;
  margin: 8px auto 28px;
  width: 72px;
  background: linear-gradient(90deg, transparent, var(--pink-soft), #e8e4ef, var(--pink-soft), transparent);
}
.card {
  background: rgba(255,255,255,0.045);
  border: 1px solid var(--line);
  border-radius: 22px;
  overflow: hidden;
  margin-bottom: 22px;
  box-shadow: 0 18px 40px rgba(0,0,0,0.28);
}
.card-media { display: block; }
.card-media img { width: 100%; aspect-ratio: 4 / 5; object-fit: cover; }
.card-body { padding: 18px 18px 20px; }
.card-body h2 {
  font-family: var(--ui);
  font-weight: 600;
  font-size: 1.12rem;
  letter-spacing: 0.01em;
  line-height: 1.3;
  color: #fff;
}
.note {
  margin: 8px 0 14px;
  color: #d7c6ce;
  font-size: 0.95rem;
}
.price-row { margin-bottom: 16px; }
.price {
  display: block;
  font-weight: 650;
  font-size: 1.45rem;
  letter-spacing: 0.01em;
  background: linear-gradient(180deg, #fff 10%, var(--pink-soft) 90%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}
.price-note {
  display: block;
  margin-top: 4px;
  color: var(--muted);
  font-size: 0.75rem;
}
.btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  min-height: 48px;
  padding: 12px 18px;
  border-radius: 999px;
  background: linear-gradient(180deg, #ff9ac4 0%, #ff4d94 100%);
  color: #2a0714;
  font-weight: 700;
  font-size: 0.98rem;
  letter-spacing: 0.02em;
  text-decoration: none;
  box-shadow: 0 8px 24px rgba(255, 77, 148, 0.28);
}
.btn:hover, .btn:focus-visible { filter: brightness(1.06); }
footer {
  text-align: center;
  padding: 10px 8px 0;
  color: var(--muted);
  font-size: 0.75rem;
}
footer p + p { margin-top: 8px; }
footer a { color: #d7c6ce; text-underline-offset: 2px; }
.legal { max-width: 34em; margin: 0 auto; }
@media (prefers-reduced-motion: reduce) {
  * { transition: none !important; }
}
"""


def pack_section() -> str:
    """Free prompt pack section (reads prompt-pack.txt)."""
    f = ROOT / "prompt-pack.txt"
    if not f.exists():
        return ""
    txt = f.read_text(encoding="utf-8")
    blocks = re.split(r"\n(?=PROMPT 0\d - |BONUS - )", txt)
    items = []
    for b in blocks[1:]:
        head, _, body = b.strip().partition("\n")
        items.append(
            "<details style=\"margin:10px 0\"><summary style=\"cursor:pointer;font-weight:600\">"
            + escape(head) + "</summary><p style=\"white-space:pre-wrap;margin:8px 0\">"
            + escape(body.split("\n\n")[0].strip()) + "</p></details>"
        )
    return (
        '<section id="prompt-pack" class="card" style="padding:18px 18px 20px;margin-bottom:28px">'
        '<h2>Free: Christmas Glam Prompt Pack</h2>'
        '<p class="note">Six copy-paste image prompts from Chrome Siren. Comment SIREN on our post, or grab them here.</p>'
        + "".join(items) +
        '<p><a class="chip" href="prompt-pack.txt" download>Download prompt-pack.txt</a></p>'
        '<p class="legal">All Chrome Siren images are AI-generated.</p></section>'
    )


def render(catalog: dict) -> str:
    site = catalog["site"]
    products = catalog["products"]
    canonical = escape(site["canonical"], quote=True)
    title = escape(site["title"])
    tagline = escape(site["tagline"])
    handle = escape(site["handle"])
    ig = escape(site["instagram"], quote=True)
    tt = escape(site["tiktok"], quote=True)
    desc = escape(
        "Finds from Sienna, Mara, Jax & Lola — AI-generated characters. "
        "Shop the products from Chrome Siren on Instagram and TikTok."
    )
    cards = "\n".join(product_card(p, i) for i, p in enumerate(products))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="theme-color" content="#0b0709">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{canonical}images/og.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{desc}">
  <meta name="twitter:image" content="{canonical}images/og.jpg">
  <link rel="icon" href="favicon.svg" type="image/svg+xml">
  <link rel="icon" href="images/favicon-32.png" sizes="32x32" type="image/png">
  <link rel="apple-touch-icon" href="images/apple-touch-icon.png">
  <link rel="manifest" href="site.webmanifest">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600&family=Outfit:wght@400;500;600;700&family=Playfair+Display:ital,wght@1,500&display=swap">
  <style>{CSS}</style>
</head>
<body>
  <div class="wrap">
    <header>
      <p class="mark">Chrome Siren</p>
      <h1>Finds</h1>
      <p class="tagline">{tagline}</p>
      <p class="chars">Sienna, Mara, Jax &amp; Lola · AI-generated characters</p>
      <div class="socials">
        <a class="chip" href="{ig}" target="_blank" rel="noopener">Instagram @{handle}</a>
        <a class="chip" href="{tt}" target="_blank" rel="noopener">TikTok @{handle}</a>
      </div>
    </header>
    <hr class="rule">
    <main>
{pack_section()}
{cards}
    </main>
    <footer>
      <p class="legal">As an Amazon Associate I earn from qualifying purchases.</p>
      <p class="legal">Sienna, Mara, Jax &amp; Lola are AI-generated characters.</p>
      <p><a href="{ig}">@{handle}</a> on Instagram and TikTok</p>
    </footer>
  </div>
</body>
</html>
"""


def write_404(site: dict) -> None:
    home = escape(site["canonical"], quote=True)
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Chrome Siren Finds</title>
  <meta http-equiv="refresh" content="0; url=./">
  <link rel="canonical" href="{home}">
  <style>
    body {{ font-family: system-ui, sans-serif; background:#0b0709; color:#f3eef2;
           display:grid; place-items:center; min-height:100vh; margin:0; }}
    a {{ color:#ff7eb3; }}
  </style>
</head>
<body>
  <p><a href="./">Chrome Siren Finds</a></p>
</body>
</html>
"""
    (ROOT / "404.html").write_text(html, encoding="utf-8")


def main() -> None:
    catalog = load_catalog()
    html = render(catalog)
    (ROOT / "index.html").write_text(html, encoding="utf-8")
    write_404(catalog["site"])
    # Verify every Amazon link in the built page carries only the locked tag.
    links = re.findall(r"https://www\.amazon\.com/[^\s\"<>]+", html)
    if not links:
        die("built page has no Amazon links")
    for url in links:
        assert_safe_url(url)
    print(f"built {ROOT / 'index.html'} with {len(catalog['products'])} product(s), {len(links)} Amazon link(s)")
    for p in catalog["products"]:
        print(f"  - {p['name']}  {p['url']}  {p['price']}")


if __name__ == "__main__":
    main()

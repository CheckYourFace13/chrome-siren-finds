# Chrome Siren Finds

Permanent link-in-bio page for the Chrome Siren Amazon finds. The Instagram (and later TikTok) bio points here once and does not change. Every new sales product is added to this page.

**Intended live URL:** https://checkyourface13.github.io/chrome-siren-finds/

Source of truth for the list is `products.json`. `index.html` is generated — do not edit it by hand.

## Rules

- Amazon links use **only** `tag=chromesiren-20`. The build script reconstructs every URL from the ASIN so another tag cannot slip in.
- List only products that have already been posted, plus the Biodance mask (the first live sales post).
- Newest product goes at the top.
- Every card has the product name, a one-line note, the price as last checked (with “price may change”), and the cover image.
- The page always carries: “As an Amazon Associate I earn from qualifying purchases.” and “Sienna, Mara, Jax & Lola are AI-generated characters.”
- No real person’s face. Covers are the locked AI characters (Sienna, Mara, Jax, Lola).
- Hosting must stay free. Do not buy a domain, paid plan, or new paid registration without Christopher’s explicit yes.

## What’s on the page now

| Product | ASIN | Price (last checked) | Posted |
| --- | --- | --- | --- |
| BIODANCE Bio-Collagen Real Deep Mask | B0B2RM68G2 | $13.99 (Dec 2, 2026, America/Chicago) | Dec 2, 2026 |

Scheduled but **not** on the page until those posts go live:

- Dec 4 — medicube Zero Pore Pads, ASIN `B09V7Z4TJG`, $13.23, cover at `/workspace/chrome-siren/growth/c16-medicube-pads/cover.jpg`
- Dec 6 — Sol de Janeiro Cheirosa ’62, ASIN `B09X3HB2BR`, $29.25, cover at `/workspace/chrome-siren/growth/c17-cheirosa-mist/cover.jpg`

## Add a product and republish

From this folder:

```bash
python3 add_product.py \
  --name "medicube Zero Pore Pads" \
  --note "Swipe one on and skin looks smoother." \
  --price "$13.23" \
  --asin B09V7Z4TJG \
  --image /workspace/chrome-siren/growth/c16-medicube-pads/cover.jpg \
  --posted 2026-12-04
```

That updates `products.json`, writes a web-optimized 4:5 cover into `images/`, and rebuilds `index.html`.

When the GitHub Pages repo is connected, add `--publish` to also push:

```bash
python3 add_product.py \
  --name "…" --note "…" --price "$…" --asin B0XXXXXXXX --image /path/to/cover.jpg \
  --posted YYYY-MM-DD \
  --publish
```

Optional flags: `--id some-slug`, `--price-checked YYYY-MM-DD`, `--crop-top 0.16` (0 = crop from the top of a tall 9:16 cover, 1 = from the bottom).

Or edit `products.json` and run `python3 build.py`.

## Hosting

Checked December 2, 2026 against the connected GitHub account `CheckYourFace13`:

- 17 repos, none with GitHub Pages already on.
- No existing `chrome-siren` or `chrome-siren-finds` repo.
- Other public repos (SeeStew, SendFable, BoatingChicago, gravyblock, LeaguePour, micstage) belong to other brands and must not host this page.

A dedicated public repo, `CheckYourFace13/chrome-siren-finds`, served with free GitHub Pages, is the cleanest path. The bio URL would be:

https://checkyourface13.github.io/chrome-siren-finds/

**Blocker (first publish):** the GitHub connector can see Christopher’s repos but cannot create a repository or push files, and `gh` is not logged in on this box. Publishing needs Christopher to create that public repo (empty is fine, free, no new account) and say it is ready. Then run `./publish.sh` (or add the product with `--publish`) and turn on GitHub Pages for the `main` branch, root folder.

Do not create the repo, buy a domain, or spend anything without his yes.

## Local preview

```bash
python3 build.py
python3 -m http.server 8080 --directory /workspace/chrome-siren/finds
```

Then open http://127.0.0.1:8080/

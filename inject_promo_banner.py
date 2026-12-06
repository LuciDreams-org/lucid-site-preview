#!/usr/bin/env python3
"""Injects partials/promo-banner.html into every page's <body>, right after
the TRACKING:BODY:END marker, between LUCID-PROMO-BANNER marker comments.
Re-run after editing the partial to refresh all pages from one source.
Idempotent: safe to run repeatedly, replaces only the marked region each time.
Site-wide (blog/guides/specialty/etc included) except SKIP_FILES."""
import glob
import re

PROMO_START, PROMO_END = "<!-- LUCID-PROMO-BANNER:START -->", "<!-- LUCID-PROMO-BANNER:END -->"
BODY_END = "<!-- TRACKING:BODY:END -->"

with open("partials/promo-banner.html") as f:
    promo_partial = f.read().strip()

promo_block = f"{PROMO_START}\n{promo_partial}\n{PROMO_END}"
promo_region_re = re.compile(re.escape(PROMO_START) + r".*?" + re.escape(PROMO_END), re.DOTALL)

changed = []
# intro.html is a standalone funnel page (native, Zellify-parity) managed by hand; never inject.
SKIP_FILES = {"intro.html"}
for path in sorted(p for p in glob.glob("**/*.html", recursive=True) if not p.startswith("partials/") and p not in SKIP_FILES):
    with open(path) as f:
        html = f.read()
    original = html

    if PROMO_START in html:
        html = promo_region_re.sub(lambda m: promo_block, html)
    elif BODY_END in html:
        html = html.replace(BODY_END, BODY_END + "\n" + promo_block, 1)
    else:
        html = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + promo_block, html, count=1)

    if html != original:
        with open(path, "w") as f:
            f.write(html)
        changed.append(path)

print(f"Injected promo banner into {len(changed)} files:")
for p in changed:
    print(" -", p)

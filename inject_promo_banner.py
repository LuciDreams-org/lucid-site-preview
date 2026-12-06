#!/usr/bin/env python3
"""Injects partials/promo-banner.html into every page's <body>, right after
the TRACKING:BODY:END marker, between LUCID-PROMO-BANNER marker comments.
Re-run after editing the partial to refresh all pages from one source.
Idempotent: safe to run repeatedly, replaces only the marked region each time.

Site-wide (blog/guides/specialty/etc included) except funnel pages, which
are auto-detected (any page is skipped, and the banner stripped back out
if present from a prior run) rather than hand-listed, so a new funnel page
added later is excluded automatically instead of silently getting a banner:
  - a meta-refresh redirect stub (0-second bounce to another URL/app -
    legacy route aliases, booking/thank-you hops, the get.lucid.now R&D
    credit funnels) - nobody ever sees these render, a banner on them is
    at best a flash of wrong content before the redirect fires.
  - intro.html, the one real rendered funnel in this repo (native,
    Zellify-parity multi-step flow) - managed by hand, never inject.
"""
import glob
import re

PROMO_START, PROMO_END = "<!-- LUCID-PROMO-BANNER:START -->", "<!-- LUCID-PROMO-BANNER:END -->"
BODY_END = "<!-- TRACKING:BODY:END -->"
REFRESH_RE = re.compile(r'http-equiv=["\']refresh["\']', re.IGNORECASE)

with open("partials/promo-banner.html") as f:
    promo_partial = f.read().strip()

promo_block = f"{PROMO_START}\n{promo_partial}\n{PROMO_END}"
promo_region_re = re.compile(re.escape(PROMO_START) + r".*?" + re.escape(PROMO_END) + r"\n?", re.DOTALL)

SKIP_FILES = {"intro.html"}

injected, stripped = [], []
for path in sorted(p for p in glob.glob("**/*.html", recursive=True) if not p.startswith("partials/")):
    with open(path) as f:
        html = f.read()
    original = html

    is_funnel = path in SKIP_FILES or REFRESH_RE.search(html)

    if is_funnel:
        if PROMO_START in html:
            html = promo_region_re.sub("", html)
    elif PROMO_START in html:
        html = promo_region_re.sub(lambda m: promo_block + "\n", html)
    elif BODY_END in html:
        html = html.replace(BODY_END, BODY_END + "\n" + promo_block, 1)
    else:
        html = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + promo_block, html, count=1)

    if html != original:
        with open(path, "w") as f:
            f.write(html)
        (stripped if is_funnel else injected).append(path)

print(f"Injected promo banner into {len(injected)} files, stripped from {len(stripped)} funnel/redirect files:")
for p in injected:
    print(" + ", p)
for p in stripped:
    print(" - ", p)

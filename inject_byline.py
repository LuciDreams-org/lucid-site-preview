#!/usr/bin/env python3
"""Injects an author byline into every built guides/*/index.html and blog/*/index.html directly
(same pattern as inject_promo_banner.py: marker-delimited region, idempotent, re-run anytime to
refresh all pages from one source). No per-article rebuild/gate/verify/PR pipeline needed for
this -- the byline is the same two authors everywhere, so it is a site-wide partial, not
per-article content.

Default author for every guide is Erez Lankri (Co-Founder/CEO - tax/accounting/bookkeeping/CFO/
business is the topic of ~all of this corpus). Add a slug to TOMER_SLUGS below for the rare
AI/automation/tech-topic guide that should carry Tomer's byline instead.

Run only once /authors/tomer-lankri/ and /authors/erez-lankri/ are actually live (byline links
to them) -- until then this would ship a 404, same reasoning build_article.py's byline logic
already follows (author is opt-in there too, for the same reason).
"""
import glob
import re

BYLINE_START, BYLINE_END = "<!-- LUCID-BYLINE:START -->", "<!-- LUCID-BYLINE:END -->"
UPDATED_RE = re.compile(r'(<p class="updated">.*?</p>)', re.DOTALL)
H1_RE = re.compile(r'(<h1>.*?</h1>)', re.DOTALL)
byline_region_re = re.compile(re.escape(BYLINE_START) + r".*?" + re.escape(BYLINE_END) + r"\n?", re.DOTALL)
# question-template pages (build_question.py) already carry their own generic
# '<p class="lc-byline">By <a href="/">Lucid</a> · Last reviewed ... · Sources ...</p>'
# line -- merge the real author into THAT line's "By ..." prefix instead of stacking a second,
# separate byline. Re-run safe: always matches and replaces the current prefix (Lucid default or
# an already-merged author), so a second run is a no-op rather than re-stacking anything.
LC_BYLINE_PREFIX_RE = re.compile(r'(<p class="lc-byline">)By <a href="[^"]*">[^<]*</a>(?:, [^·]*?)?(?=\s*·)')
# blog template (build_blog.py / SEObot import): no "updated" paragraph, has
# <div class="article-meta"><time ...>...</time> &middot; N min read</div> right after the h1.
ARTICLE_META_RE = re.compile(r'(<div class="article-meta">.*?</div>)', re.DOTALL)

AUTHORS = {
    "tomer": {"name": "Tomer Lankri", "title": "Co-Founder and CTO, Lucid", "slug": "tomer-lankri"},
    "erez": {"name": "Erez Lankri", "title": "Co-Founder and CEO, Lucid", "slug": "erez-lankri"},
}
TOMER_SLUGS = set()  # add guide slugs here that should carry Tomer's byline instead of Erez's

# guides/ (minified, has url) and blog/ (spaced, no url) format the same placeholder differently
OLD_AUTHOR_LD_RE = re.compile(
    r'"author":\s*\{"@type":\s*"Organization",\s*"name":\s*"Lucid"(?:,\s*"url":\s*"https://www\.lucid\.now/")?\}')


def byline_for(slug):
    a = AUTHORS["tomer"] if slug in TOMER_SLUGS else AUTHORS["erez"]
    block = ('<p class="byline">By <a href="/authors/%s/">%s</a>, %s</p>' %
             (a["slug"], a["name"], a["title"]))
    ld = ('"author":{"@type":"Person","name":"%s","url":"https://www.lucid.now/authors/%s/"}' %
          (a["name"], a["slug"]))
    return a, block, ld


def main():
    injected, skipped = [], []
    paths = sorted(glob.glob("guides/*/index.html")) + sorted(glob.glob("blog/*/index.html"))
    for path in paths:
        slug = path.split("/")[1]
        with open(path, encoding="utf-8") as f:
            html = f.read()
        original = html
        a, block, ld = byline_for(slug)
        wrapped = BYLINE_START + "\n" + block + "\n" + BYLINE_END

        if LC_BYLINE_PREFIX_RE.search(html):
            # merge into the page's own existing attribution line, don't stack a second one
            merged = r'\1By <a href="/authors/%s/">%s</a>, %s' % (a["slug"], a["name"], a["title"])
            html = LC_BYLINE_PREFIX_RE.sub(merged, html, count=1)
        elif BYLINE_START in html:
            html = byline_region_re.sub(wrapped + "\n", html)
        elif UPDATED_RE.search(html):
            html = UPDATED_RE.sub(lambda m: m.group(1) + "\n" + wrapped, html, count=1)
        elif ARTICLE_META_RE.search(html):
            html = ARTICLE_META_RE.sub(lambda m: m.group(1) + "\n" + wrapped, html, count=1)
        elif H1_RE.search(html):
            # question-style pages (build_question.py template) have no "Updated" line at all
            html = H1_RE.sub(lambda m: m.group(1) + "\n" + wrapped, html, count=1)
        else:
            skipped.append(path)
            continue

        if OLD_AUTHOR_LD_RE.search(html):
            html = OLD_AUTHOR_LD_RE.sub(ld.replace("\\", "\\\\"), html, count=1)

        if html != original:
            with open(path, "w", encoding="utf-8") as f:
                f.write(html)
            injected.append(path)

    print(f"Injected byline into {len(injected)} guide pages, {len(skipped)} skipped (no <p class=\"updated\"> found):")
    for p in skipped:
        print(" ! ", p)


if __name__ == "__main__":
    main()

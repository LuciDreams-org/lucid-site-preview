#!/usr/bin/env python3
"""Injects partials/roadmap-addon.html (the free $100M Practice Roadmap promo card) into every
/guides/<slug>/ page and every medical blog post listed in partials/roadmap-addon-blog-pages.txt,
between LUCID-ROADMAP-ADDON marker comments. Idempotent: any existing marked region is stripped and
re-inserted by the same rule, so a second run changes nothing.

Usage: python3 inject_roadmap_addon.py [--dry-run] [--remove] [path ...]   (no paths = every page in scope)
  --remove          strip every marked region site-wide (one-step removal; also happens automatically if
                    partials/roadmap-addon.html is emptied, then just run the script or build.sh)
Scope lives in partials/roadmap-addon-scope.txt (globs, ! = exclude).

Placement rule (one rule for every template): the card goes immediately BEFORE a top-level <h2> of the
article body, namely the first such <h2> that starts at or after one third of the way through the
article body (body = first top-level <h2> up to the FAQ heading or the end of the content container),
never the first <h2>. "Top-level" = same ancestor path as the article's first <h2>, so it can never land
inside a table, list, details, blockquote, FAQ section or another card. FAQ / free-resources headings are
never used as anchors. Fallback when fewer than two usable <h2>s exist: right before the FAQ heading or,
failing that, at the end of the content container.
Non-article pages (specialty, service pages): the card is its own <section> placed between top-level
<main> sections, immediately before the FAQ section if there is one, else before the closing CTA section
(class contains "cta"), else at the end of <main>.

Skipped (and stripped if previously injected): noindex pages, meta-refresh redirect stubs, guides/index.html
(hub), and the roadmap page itself (resources/). Called from guide-publish.py after the build step and
from build.sh, so new guides get it automatically.
"""
import glob, os, re, sys

START, END = "<!-- LUCID-ROADMAP-ADDON:START -->", "<!-- LUCID-ROADMAP-ADDON:END -->"
ROOT = os.path.dirname(os.path.abspath(__file__))
REGION_RE = re.compile(re.escape(START) + r".*?" + re.escape(END) + r"\n?", re.DOTALL)
NOINDEX_RE = re.compile(r'<meta[^>]+name=["\']robots["\'][^>]*noindex', re.I)
REFRESH_RE = re.compile(r'http-equiv=["\']refresh["\']', re.I)
TAG_RE = re.compile(r"<!--.*?-->|<(script|style)\b.*?</\1\s*>|<(/?)([a-zA-Z][a-zA-Z0-9]*)\b([^>]*)>", re.S | re.I)
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
BAD_ANCESTORS = {"table", "ul", "ol", "li", "details", "blockquote", "aside", "figure", "form", "nav", "header", "footer", "dl"}
SKIP_H2 = re.compile(r"faq|frequently asked|free resources|free-resources", re.I)


def read_partial():
    with open(os.path.join(ROOT, "partials/roadmap-addon.html")) as f:
        return f.read().strip()


def render(body, kind):
    card = body.replace("__CTA__", kind + "_roadmap_addon")
    if kind == "page":
        card = f'<section class="rm-addon-sec"><div class="wrap">\n{card}\n</div></section>'
    return f"{START}\n{card}\n{END}\n"


def find_section_anchor(html):
    """Offset of the top-level <section> before which a standalone card goes (page kind), or None."""
    m = re.search(r"<main\b[^>]*>", html)
    if not m:
        return None
    end = html.find("</main>", m.end())
    end = end if end > 0 else len(html)
    stack, secs = [], []
    for t in TAG_RE.finditer(html, m.end(), end):
        if t.group(3) is None:
            continue
        closing, name, attrs = t.group(2) == "/", t.group(3).lower(), t.group(4)
        if name in VOID or attrs.rstrip().endswith("/"):
            continue
        if not closing:
            if name == "section" and not stack:
                secs.append((t.start(), attrs))
            stack.append(name)
        else:
            for i in range(len(stack) - 1, -1, -1):
                if stack[i] == name:
                    del stack[i:]
                    break
    for off, attrs in secs:
        if re.search(r'faq', attrs, re.I):
            return off
    for off, attrs in reversed(secs):
        if re.search(r'cta', attrs, re.I):
            return off
    return end if secs else None


def find_anchor(html):
    """Return the offset to insert at, or None."""
    m = re.search(r"<main\b", html)
    base = m.start() if m else 0
    stack, h2s, closes = [], [], []  # h2s: (offset, path tuple, heading text/id)
    for t in TAG_RE.finditer(html, base):
        if t.group(3) is None:
            continue
        closing, name, attrs = t.group(2) == "/", t.group(3).lower(), t.group(4)
        if name in VOID or attrs.rstrip().endswith("/"):
            continue
        if not closing:
            if name == "h2":
                end = html.find("</h2", t.end())
                label = attrs + " " + re.sub(r"<[^>]+>", "", html[t.end():end if end > 0 else t.end() + 200])
                h2s.append((t.start(), tuple(stack), label))
            stack.append((name, attrs))
        else:
            for i in range(len(stack) - 1, -1, -1):
                if stack[i][0] == name:
                    if i < len(stack) and h2s and tuple(stack[:i]) == h2s[0][1][:i] and len(h2s[0][1]) > i:
                        closes.append((t.start(), tuple(stack[:i])))
                    del stack[i:]
                    break
    usable = [h for h in h2s if not any(a[0] in BAD_ANCESTORS for a in h[1])
              and not any("faq" in a[1].lower() and a[0] in ("section", "div") for a in h[1])]
    if not usable:
        return None
    names = lambda h: tuple(a[0] for a in h[1])
    path = usable[0][1]
    cands = [h for h in usable if names(h) == names(usable[0]) and not SKIP_H2.search(h[2])]
    faq = [h for h in usable if names(h) == names(usable[0]) and SKIP_H2.search(h[2]) and h[0] > cands[0][0]] if cands else []
    # end of the content container (the element that holds the first h2): first close of that exact container after the first h2
    cont = path
    end = None
    if cands:
        for off, p in closes:
            if off > cands[0][0] and p == cont[:-1] and len(cont) > 0:
                end = off
                break
    if not cands:
        return None
    first = cands[0][0]
    stop = faq[0][0] if faq else (end if end else len(html))
    if len(cands) >= 2:
        target = first + (stop - first) / 3.0
        for h in cands[1:]:
            if h[0] >= target:
                return h[0]
        return cands[-1][0]
    return faq[0][0] if faq else end


def eligible(rel, html):
    return not (NOINDEX_RE.search(html) or REFRESH_RE.search(html))


def kind_of(rel):
    return "guide" if rel.startswith("guides/") else "blog" if rel.startswith("blog/") else "page"


ALWAYS_SKIP = ("intro.html", "guides/index.html", "blog/index.html")


def in_scope():
    inc, exc = [], []
    with open(os.path.join(ROOT, "partials/roadmap-addon-scope.txt")) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            (exc if line.startswith("!") else inc).append(line.lstrip("!"))
    files = set()
    for pat in inc:
        files.update(glob.glob(pat, recursive=True))
    for pat in exc:
        files -= set(glob.glob(pat, recursive=True))
    return sorted(f for f in files if f.endswith(".html") and f not in ALWAYS_SKIP and not f.startswith(("resources/", "thank-you/", "partials/")))


def main():
    os.chdir(ROOT)
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry-run" in sys.argv
    partial = read_partial()
    remove = "--remove" in sys.argv or not partial
    if remove:
        everywhere = sorted(p for p in glob.glob("**/*.html", recursive=True) if not p.startswith("partials/"))
        todo = [(p, kind_of(p)) for p in (args or everywhere)]
    else:
        todo = [(p, kind_of(p)) for p in (args or in_scope())]
    changed, skipped, noanchor = [], [], []
    for rel, kind in todo:
        if not os.path.isfile(rel):
            skipped.append(rel)
            continue
        with open(rel, encoding="utf-8") as f:
            orig = f.read()
        if START not in orig and remove:
            continue
        html = REGION_RE.sub("", orig)
        if not remove:
            if rel in ALWAYS_SKIP or rel.startswith(("resources/", "thank-you/")) or not eligible(rel, html):
                skipped.append(rel)
            else:
                pos = find_anchor(html) if kind != "page" else find_section_anchor(html)
                if pos is None:
                    noanchor.append(rel)
                else:
                    html = html[:pos] + render(partial, kind) + html[pos:]
        if html != orig:
            changed.append(rel)
            if not dry:
                with open(rel, "w", encoding="utf-8") as f:
                    f.write(html)
    print(f"roadmap add-on ({'REMOVE' if remove else 'inject'}): {len(changed)} files changed, {len(skipped)} skipped, {len(noanchor)} without anchor")
    for p in changed:
        print(" ~", p)
    for p in noanchor:
        print(" ! no anchor:", p)


if __name__ == "__main__":
    main()

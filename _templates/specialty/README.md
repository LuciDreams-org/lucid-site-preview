# Specialty page template (mobile first)

Reuse for every specialty. One JSON file of content per specialty, one script renders the page.
Reference: `orthopedics.json` -> `specialty/orthopedics.html`.

## WARNING: run the roundtrip check first
Always run `python3 -I _templates/specialty/check_roundtrip.py` (from the repo root or anywhere) before regenerating a page and before merging any change to `build_specialty.py` or a specialty JSON. It rebuilds every JSON on a throwaway copy, runs `inject_tracking.py`, `inject_promo_banner.py` and `inject_roadmap_addon.py`, and diffs the result against the committed HTML. It exits 1 on any difference. Pass slugs to check only some pages. If it reports a diff, either the HTML was edited by hand (back-port the edit into the JSON first, or the next regenerate deletes it) or the JSON changed on purpose (then commit the regenerated HTML with it). The roadmap add-on card is not in the JSON: `inject_roadmap_addon.py` owns it.

## Steps
1. Copy `orthopedics.json` to `<slug>.json`, fill every field (see limits below).
2. From the repo root run: `python3 -I _templates/specialty/build_specialty.py _templates/specialty/<slug>.json`
   - Existing page (11 specialties): edits `specialty/<slug>.html` in place. Nav, footer, tracking are kept from that file.
   - New specialty: `... <slug>.json --new --shell specialty/orthopedics.html` writes `specialty/<slug>/index.html` with a trailing slash canonical.
3. Check ASCII only, one H1, JSON-LD parses, banned words (BARON-RULES.md), then screenshot at 375 px and desktop.
4. Add the page to sitemap.xml. Add `<!-- GATE:testimonial -->` pages to BUILD-TODO.md.

## What the template contains (same look as the live specialty pages)
hero (h1 + one sentence + 2 buttons) -> what Lucid handles (6 short cards) -> 3 money problems (cards with "How Lucid handles it") -> why Lucid (4 fixed cards) -> price (fixed approved sentence) -> testimonial (omit if none) -> FAQ (5, closed) -> related links (collapsed) -> closing call to action.
The hero, handle, why and CTA sections reuse the existing classes in styles.css. Added sections use `specialty.css` (inlined into each page head).

## Fields that are not in the template
Optional, copied verbatim from the live page when a page carries content the template cannot model. Prefer the structured fields when you can.
- `testimonial`: one `{text, by}` object, or a list of them (one figure each).
- `planning_ahead_html`: the `<p class="rel-intext">Planning ahead? Read: ...</p>` line inside the price box.
- `related_cards_html`: the `<!-- REL-LINKS:START -->` ... `<!-- REL-LINKS:END -->` "Related guides and services" cards.
- `related_line_html`: a trailing "Related:" paragraph after the closing call to action.
- `after_handle_html`, `before_faq_html`, `after_links_html`: extra full sections (intro prose, free-resource card, Sources) at those three spots.

## Mobile limits (95% of traffic is mobile)
- Hero sentence under 25 words. No emoji in the H1.
- Handle cards: 6 max, one line of 12 words or fewer each.
- Pain card: problem 1 to 2 sentences (under 30 words), how 1 to 2 sentences (under 35 words).
- FAQ: exactly 5, answers 2 to 4 sentences, closed by default. Related links stay collapsed.
- No tables in the page, no sticky bars, no new JS or images.

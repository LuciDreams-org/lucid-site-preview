#!/usr/bin/env python3
"""Builds /podcasts/ (hub), /podcasts/<slug>/ (one page per show) and /affiliates/.
Sources (repo root): podcasts-data.json (shows, art, counts, audio urls), podcasts-reels.json (reels from
@tomerbuilds + partner IG; thumbnails + self-hosted mp4 in assets/podcasts/reels), podcasts-content.json
(episode summaries/takeaways), podcasts-transcripts/<key>.json (whisper transcripts), podcasts.css.
Shell (tracking, promo banner, nav, footer) is taken from resources/index.html.
Run: python3 build_podcasts.py
"""
import json, re, html, os

ROOT = os.path.dirname(os.path.abspath(__file__))
J = lambda p, default=None: json.load(open(os.path.join(ROOT, p))) if os.path.exists(os.path.join(ROOT, p)) else default
D = J("podcasts-data.json")
SHOWS = D["shows"]
REELS = J("podcasts-reels.json", [])
CONTENT = J("podcasts-content.json", {})
CAL = "https://calendly.com/tomerlankri/30min?utm_source=lucid-site&utm_medium=partners-page"
SITE = "https://www.lucid.now"

# order: biggest first (Tomer 2026-12-16): Practice of the Practice, Resting Stitch Face, Podiatry Practice Mastery, rest
ORDER = ["joesanok", "restingstitchface", "donpelto", "mommydentist", "elishaslee", "carolynsolo", "ymyhealth",
         "anishdesai", "stephenlewellis", "danielwesemann", "chrishutchins"]
SLUG = {"joesanok": "practice-of-the-practice", "restingstitchface": "resting-stitch-face", "donpelto": "podiatry-practice-mastery",
        "mommydentist": "mommy-dentists-in-business", "elishaslee": "elishas-space", "carolynsolo": "future-template-parent",
        "ymyhealth": "ymyhealth-podcast", "anishdesai": "underdog-physician", "stephenlewellis": "above-and-beyond-dermatology",
        "danielwesemann": "peplaus-ghost", "chrishutchins": "the-signal-room"}
NAME = {"joesanok": "The Practice of the Practice", "donpelto": "Podiatry Practice Mastery",
        "mommydentist": "Mommy Dentists in Business", "elishaslee": "Elisha's Space",
        "carolynsolo": "Future Template Parent", "ymyhealth": "The YMyHealth Podcast",
        "anishdesai": "The Underdog Physician", "restingstitchface": "The Resting Stitch Face Podcast",
        "stephenlewellis": "Above & Beyond Dermatology", "danielwesemann": "Peplau's Ghost",
        "chrishutchins": "The Signal Room"}
TAG = {"joesanok": "Therapy practice owners", "donpelto": "Podiatry", "mommydentist": "Dentistry", "elishaslee": "Counseling",
       "carolynsolo": "EMDR therapists", "ymyhealth": "Wellness", "anishdesai": "Physician founders",
       "restingstitchface": "Women in medicine", "stephenlewellis": "Dermatology", "danielwesemann": "Psychiatric NPs",
       "chrishutchins": "Healthcare AI"}
HOST = {"joesanok": "Joe Sanok", "donpelto": "Don Pelto, DPM", "mommydentist": "Dr. Grace Yum", "elishaslee": "Elisha Lee",
        "carolynsolo": "Carolyn Solo", "ymyhealth": "Melissa Schenkman and Julie Woon", "anishdesai": "Dr. Anish Desai",
        "restingstitchface": "Dr. Erin Sheffield and Dr. Sarah Harding", "stephenlewellis": "Dr. Stephen Lewellis",
        "danielwesemann": "Dan Wesemann, DNP", "chrishutchins": "Chris Hutchins"}
BLURB = {
    "joesanok": "The business of running a therapy practice, from one of the biggest voices in private practice.",
    "restingstitchface": "Two oral surgeons on careers, burnout, parenting and practice life. Lucid has been on air.",
    "donpelto": "Practice growth for established podiatry owners, with a catalog of 900+ episodes.",
    "mommydentist": "Dentist moms building businesses and lives they love.",
    "elishaslee": "Counseling and honest conversations on healing, trauma and burnout.",
    "carolynsolo": "Business coaching for EMDR therapists and therapist parents.",
    "ymyhealth": "Wellness and healthcare insights, by millennials for millennials.",
    "anishdesai": "Physicians who feel like underdogs, building businesses and health tech.",
    "stephenlewellis": "Physicians who want to own their practice, direct-pay models included.",
    "danielwesemann": "Psychiatric-mental health NPs and the business of independent practice.",
    "chrishutchins": "AI strategy, governance and ethics for healthcare leaders.",
}
ABOUT = {
    "joesanok": [
        "Practice of the Practice is a podcast and community for therapists and counselors who own, or want to own, a private practice. Founder Joe Sanok publishes new episodes several times a week, and the catalog now runs past 600 episodes on Apple Podcasts.",
        "The show covers the practical side of a counseling business: marketing, hiring, systems, group practices and the money behind them. A dedicated track for group practice owners sits alongside the main feed, and the network also runs a membership community and an annual group practice conference."],
    "restingstitchface": [
        "The Resting Stitch Face Podcast is hosted by two oral and maxillofacial surgeons, Dr. Erin Sheffield and Dr. Sarah Harding. It is a candid, funny conversation about life as a woman in medicine and dentistry: career pivots, burnout, parenting, friendships, failure, imposter syndrome and boundaries.",
        "Episodes usually run 45 to 65 minutes and feature dentists and surgeons at every stage, from new graduates to practice owners, including conversations on private practice versus DSO life. The hosts publish a steady stream of short clips on Instagram."],
    "donpelto": [
        "Podiatry Practice Mastery is hosted by Don Pelto, DPM, who has run a private podiatry practice in Central Massachusetts since 2009 and has mentored other podiatrists since 2015. The show is written for established practice owners who want to grow revenue toward seven figures without adding hours.",
        "Most episodes are short, practical talks on how Don runs his own practice, mixed with guest interviews and live lectures. The back catalog is one of the largest in medicine, with more than 900 episodes on Apple Podcasts."],
    "mommydentist": [
        "Mommy Dentists in Business is a podcast and community of dentist mothers who run, or want to run, their own practices. The show, hosted by Dr. Grace Yum, covers building a business and a family at the same time, from the first practice purchase to team culture and time management.",
        "The community around the podcast includes a members-only portal and a newsletter, and the feed holds about 100 episodes on Apple Podcasts."],
    "elishaslee": [
        "Elisha's Space is a counseling podcast hosted by Elisha Lee, a credentialed pastoral counselor who runs Restoring You Christian Counseling in Catonsville, Maryland. Weekly episodes mix solo teaching and interviews about healing, trauma, anxiety, depression, burnout and marriage.",
        "The feed holds more than 200 episodes and speaks to a faith-minded audience looking for practical counseling guidance."],
    "carolynsolo": [
        "Future Template Parent is hosted by Carolyn Solo, a business coach for EMDR therapists and therapist parents. The show teaches EMDR therapists how to build intensive-format practices, work fewer hours, earn more and keep a healthy balance between work and family.",
        "Episodes are mostly solo teaching from Carolyn, with interviews with other EMDR and intensive therapists. The feed holds more than 180 episodes on Apple Podcasts."],
    "ymyhealth": [
        "The YMyHealth Podcast is a weekly show by millennials, for millennials, on healthcare that actually makes sense. Hosts Melissa Schenkman and Julie Woon talk with experts and patients about everyday health, insurance, prescriptions, mental health and survivor stories.",
        "The first episode aired in December 2024 and the feed now holds more than 110 episodes on Apple Podcasts."],
    "anishdesai": [
        "The Underdog Physician is a biweekly interview show for pre-med students, medical students, residents and attending physicians who feel like underdogs. Host Dr. Anish Desai, a board-certified internal medicine hospitalist and digital health advisor, talks with physician entrepreneurs, executives and health-tech founders.",
        "The catalog holds more than 100 episodes on Apple Podcasts and leans toward business, entrepreneurship and health technology."],
    "stephenlewellis": [
        "Above & Beyond Dermatology, formerly The Direct Care Derm, is hosted by Dr. Stephen Lewellis, a board-certified dermatologist who runs an independent practice in central Wisconsin. The show helps physicians, especially dermatologists, become independent owners, including direct-pay and insurance-free models.",
        "Guests cover marketing, law, technology, entrepreneurship and finance. Episodes run 36 to 61 minutes and the feed holds about 75 episodes on Apple Podcasts."],
    "danielwesemann": [
        "Peplau's Ghost is a podcast for psychiatric-mental health nurse practitioners (PMHNPs), PMHNP students and faculty who want to use psychotherapy in practice. Host Dan Wesemann, DNP, interviews program directors, researchers and clinicians.",
        "The show is published on Buzzsprout and the feed holds about 70 episodes on Apple Podcasts. Dan recorded a special episode with Lucid in December 2026."],
    "chrishutchins": [
        "The Signal Room with Chris Hutchins is a healthcare AI show on strategy, governance and ethical leadership. Chris Hutchins, founder of Hutchins Data Strategy Consultants, interviews health system executives, clinicians and health-tech leaders about how AI is really being used in care and operations.",
        "Episodes are published as audio and as full video on YouTube, and the feed holds close to 70 episodes."],
}
RELATION = {
    "joesanok": ("Partner and sponsor", "Lucid is a sponsor and partner of Practice of the Practice. Erez Lankri recorded a podcast interview with Joe Sanok on December 16, 2026 about the money mistakes practice owners make heading into 2027. The episode is scheduled to air on December 29, 2026, and this page will link to it once it is live."),
    "restingstitchface": ("Guest episode and sponsor", "Tomer and Erez Lankri joined Dr. Erin Sheffield and Dr. Sarah Harding for a full episode on October 22, 2026, and Lucid continues to sponsor the show. The episode, a list of short clips and the full transcript are below."),
    "donpelto": ("Sponsor", "Lucid sponsors Podiatry Practice Mastery. Don Pelto, DPM, mentions Lucid's accounting and bookkeeping support for podiatry practices on air, including in his November 24, 2026 episode about setting up a routine foot care half-day."),
    "mommydentist": ("Community partner", "Lucid partners with the Mommy Dentists in Business community and shares an offer with its members through the community's member portal."),
    "elishaslee": ("Partner", "Lucid partners with Elisha's Space to bring practical bookkeeping and tax support to counselors and therapy practice owners who follow the show."),
    "carolynsolo": ("Guest episode and partner", "Erez and Tomer Lankri joined Carolyn Solo for Episode 179, published December 16, 2026: back-office finances for therapists. The episode, short clips and the full transcript are below."),
    "ymyhealth": ("Sponsor", "Lucid sponsors The YMyHealth Podcast, and the hosts read a Lucid message in recent episodes. Lucid is one place for bookkeeping, taxes, tax credits and CFO services, built for healthcare practice owners."),
    "anishdesai": ("Partner", "Lucid partners with The Underdog Physician to reach physicians who are building businesses. A guest conversation with the Lucid team is planned."),
    "stephenlewellis": ("Partner", "Lucid partners with Above & Beyond Dermatology and has a dedicated page for the show's listeners, built for physicians who want to own an independent practice."),
    "danielwesemann": ("Guest episode and partner", "Lucid joined Dan Wesemann for a special episode of Peplau's Ghost, published December 14, 2026, about the part of private practice nobody teaches well: the money. The episode, short clips and the full transcript are below."),
    "chrishutchins": ("Guest episode and partner", "Tomer and Erez Lankri joined Chris Hutchins for a full episode of The Signal Room on October 21, 2026 about giving medical practice owners a clear, current view of their money. The episode, short clips and the full transcript are below."),
}
EP = {
    "restingstitchface": {"title": "Your Practice is Busy, But Are You Actually Making Money? | Medical & Dental Practice Finances", "iso": "2026-10-22", "pretty": "October 22, 2026",
        "apple": "https://podcasts.apple.com/us/podcast/your-practice-is-busy-but-are-you-actually-making-money/id1827598652?i=1000797579324", "guests": "Tomer Lankri and Erez Lankri"},
    "carolynsolo": {"title": "Episode 179: Back-Office Finances for Therapists with the Founders of Lucid", "iso": "2026-12-16", "pretty": "December 16, 2026",
        "apple": "https://podcasts.apple.com/us/podcast/episode-179-back-office-finances-for-therapists-with/id1690348053?i=1000807834106", "guests": "Erez Lankri and Tomer Lankri"},
    "danielwesemann": {"title": "SPECIAL EPISODE: Introducing Lucid.Now Sponsor", "iso": "2026-12-14", "pretty": "December 14, 2026",
        "apple": "https://podcasts.apple.com/us/podcast/special-episode-introducing-lucid-now-sponsor/id1765001553?i=1000807505272",
        "page": "https://www.buzzsprout.com/2387978/episodes/20257395", "guests": "Tomer and Erez Lankri"},
    "chrishutchins": {"title": "Medical Practice Accounting Without the Blind Spots | Tomer & Erez Lankri", "iso": "2026-10-21", "pretty": "October 21, 2026",
        "apple": "https://podcasts.apple.com/us/podcast/medical-practice-accounting-without-the-blind-spots/id1850988366?i=1000797383813",
        "spotify": "https://open.spotify.com/episode/4qk54sgO7G85qjK4EGGuym", "page": "https://signalroompodcast.com/episodes/medical-practice-financial-visibility",
        "yt": "eyigVLL9ClE", "guests": "Tomer Lankri and Erez Lankri"},
}
SPONSOR_EPS = {
    "donpelto": [("How I Set Up a Routine Foot Care Half-Day: 6 Steps", "November 24, 2026", "https://podcasts.apple.com/us/podcast/how-i-set-up-a-routine-foot-care-half-day-6-steps/id1547906476?i=1000803873434")],
    "ymyhealth": [("Faith, Health, and Healing: Exploring the Mind-Body Connection", "December 4, 2026", "https://share.transistor.fm/s/5b2590ac"),
                  ("Holiday Mental Health and Suicide Prevention: Supporting Loved Ones", "November 19, 2026", "https://share.transistor.fm/s/e90bacc2"),
                  ("How Outdoor Adventure Builds Mental-Health Skills", "November 12, 2026", "https://share.transistor.fm/s/1b4ea60d"),
                  ("How to Navigate Emotional Change and Strengthen Mental Health", "November 5, 2026", "https://share.transistor.fm/s/1cac6340")],
}
SOCIAL = {"restingstitchface": [
    ("Facebook: Lucid Financials, Nov 23, 2026", "https://www.facebook.com/reel/2287702135132162"),
    ("LinkedIn: Lucid Financials, Dec 2, 2026", "https://www.linkedin.com/feed/update/urn:li:ugcPost:7533885599582294016"),
    ("LinkedIn: Lucid Financials, Dec 8, 2026", "https://www.linkedin.com/feed/update/urn:li:ugcPost:7536059880609038336"),
    ("LinkedIn: Tomer Lankri, Dec 8, 2026", "https://www.linkedin.com/feed/update/urn:li:share:7536059721385177088")]}
TOPICS = [
    ("Visibility before growth", "Revenue is not profit, and a healthy bank balance is not a healthy practice. Owners need current numbers, not year-old reports."),
    ("AI that shows its work", "AI is fastest at categorizing and reconciling, but only when trained for the job and checked by a qualified professional."),
    ("The month-end close", "Monthly bank reconciliation and clean books make tax time, lending and selling a practice painless."),
    ("Hiring and pay", "The first associate changes cash flow for months. Plan the runway before you make the offer."),
    ("Tax strategy for owners", "Entity choice, owner pay, S corp timing and estimated taxes decide how much of your profit you actually keep."),
    ("Burnout and money", "Running a practice blind is stressful. Clear financials are one of the quickest ways to take weight off an owner."),
]

e = lambda s: html.escape(s or "", quote=True)
PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>'
CSS = open(os.path.join(ROOT, "podcasts.css"), encoding="utf8").read()


def shell():
    src = open(os.path.join(ROOT, "resources/index.html"), encoding="utf8").read()
    src = re.sub(r'(<link rel="stylesheet" href="/styles\.css[^>]*>)\s*<style>.*?</head>', r"\1\n@@STYLE@@\n</head>", src, flags=re.S)
    assert "@@STYLE@@" in src
    head, rest = src.split("<main>", 1)
    _, foot = rest.split("</main>", 1)
    if "/podcasts/" not in foot:
        foot = foot.replace('<li><a href="/resources/">Resources</a></li></ul></div>',
                            '<li><a href="/resources/">Resources</a></li><li><a href="/podcasts/">Podcasts</a></li><li><a href="/affiliates/">Affiliates</a></li></ul></div>')
    assert "/podcasts/" in foot
    return head, foot


def meta(head, title, desc, path, image=None, ld=None):
    head = re.sub(r"<title>.*?</title>", lambda m: f"<title>{e(title)}</title>", head)
    head = re.sub(r'(<meta name="description" content=")[^"]*"', lambda m: m.group(1) + e(desc) + '"', head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*"', lambda m: m.group(1) + SITE + path + '"', head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*"', lambda m: m.group(1) + e(title) + '"', head)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*"', lambda m: m.group(1) + e(desc) + '"', head)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*"', lambda m: m.group(1) + SITE + path + '"', head)
    if image:
        head = re.sub(r'(<meta property="og:image" content=")[^"]*"', lambda m: m.group(1) + SITE + image + '"', head)
    if ld:
        head = head.replace("@@STYLE@@", "@@STYLE@@\n" + "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld))
    return head


JS = """<script>
(function(){
function fmt(s){if(!isFinite(s))return'0:00';var m=Math.floor(s/60),x=Math.floor(s%60);return m+':'+(x<10?'0':'')+x}
var cur=null;
document.querySelectorAll('.pl').forEach(function(pl){
  var a=new Audio();a.preload='none';a.src=pl.dataset.src;
  var b=pl.querySelector('button'),r=pl.querySelector('input'),t=pl.querySelector('.t');
  b.addEventListener('click',function(){
    if(pl.dataset.failed){window.open(pl.dataset.fallback||pl.dataset.src,'_blank','noopener');return}
    if(a.paused){if(cur&&cur!==a)cur.pause();cur=a;a.play().catch(function(){window.open(pl.dataset.fallback||pl.dataset.src,'_blank','noopener')})}else a.pause();
  });
  a.addEventListener('error',function(){pl.dataset.failed='1';t.textContent='Open episode';pl.classList.remove('on')});
  a.addEventListener('play',function(){pl.classList.add('on');b.setAttribute('aria-label','Pause')});
  a.addEventListener('pause',function(){pl.classList.remove('on');b.setAttribute('aria-label','Play')});
  a.addEventListener('loadedmetadata',function(){t.textContent=fmt(a.duration)});
  a.addEventListener('timeupdate',function(){if(a.duration){r.value=a.currentTime/a.duration*1000;t.textContent=fmt(a.currentTime)+' / '+fmt(a.duration)}});
  r.addEventListener('input',function(){if(a.duration)a.currentTime=r.value/1000*a.duration});
});
document.querySelectorAll('.ep-vid').forEach(function(v){
  v.addEventListener('click',function(){var f=document.createElement('iframe');f.src='https://www.youtube-nocookie.com/embed/'+v.dataset.yt+'?autoplay=1&rel=0';f.allow='autoplay; encrypted-media; picture-in-picture';f.allowFullscreen=true;f.title=v.getAttribute('aria-label');v.appendChild(f);v.querySelector('.pbtn').style.display='none'},{once:true});
});
document.querySelectorAll('.clip').forEach(function(c){
  var b=c.querySelector('.clip-play');if(!b)return;
  b.addEventListener('click',function(){
    document.querySelectorAll('.clip video').forEach(function(o){o.pause()});
    var v=document.createElement('video');v.src=c.dataset.src;v.poster=c.dataset.poster;v.controls=true;v.autoplay=true;v.playsInline=true;v.setAttribute('playsinline','');v.preload='auto';
    var box=c.querySelector('.clip-media');box.innerHTML='';box.appendChild(v);v.play().catch(function(){});
  },{once:true});
});
})();
</script>"""


def clean_caption(c):
    c = c or ""
    try:
        c = c.encode("cp1252").decode("utf8")
    except Exception:
        try: c = c.encode("latin1").decode("utf8")
        except Exception: pass
    c = re.sub(r"[^\x20-\x7e\n\u2019\u2018\u201c\u201d\u2013\u2014]", "", c).replace("**", "")
    c = re.sub(r"(\s#\w+)+\s*$", "", c.strip())
    return re.sub(r"[ \t]+", " ", c).strip()


def reel_hook(c):
    c = clean_caption(c).replace("\n", " ")
    first = re.split(r"(?<=[.!?])\s", c, maxsplit=1)[0]
    return first[:110].rstrip(" .") if first else "Clip"


def clip_html(r):
    code = r["code"]; hook = reel_hook(r["caption"])
    body = clean_caption(r["caption"]).replace("\n", " ")
    body = body[:230].rsplit(" ", 1)[0] + "..." if len(body) > 230 else body
    owner = "@restingstitchfacepodcast" if r["handle"] == "restingstitchfacepodcast" else "@tomerbuilds"
    links = [f'<a href="https://www.instagram.com/p/{code}/" target="_blank" rel="noopener">Instagram</a>']
    seen = set()
    for l in r.get("linkedin", []):
        who = "Lucid on LinkedIn" if "lucid" in l["who"] else ("Tomer on LinkedIn" if "tomer" in l["who"] else "Erez on LinkedIn")
        if who in seen: continue
        seen.add(who); links.append(f'<a href="{e(l["url"])}" target="_blank" rel="noopener">{who}</a>')
    return f'''<article class="clip" data-src="/assets/podcasts/reels/{code}.mp4" data-poster="/assets/podcasts/reels/{code}.webp">
<div class="clip-media"><img src="/assets/podcasts/reels/{code}.webp" alt="{e(hook)}" width="270" height="480" loading="lazy" decoding="async"><button type="button" class="clip-play" aria-label="Play clip: {e(hook)}"><span>{PLAY}</span></button></div>
<h3>{e(hook)}</h3><p class="clip-cap">{e(body)}</p><p class="clip-meta">{e(owner)} &middot; {e(r["date"])}</p><div class="ep-links">{"".join(links)}</div></article>'''


def transcript_html(key):
    p = os.path.join(ROOT, "podcasts-transcripts", f"{key}.json")
    if not os.path.exists(p):
        return ""
    segs = json.load(open(p))["segs"]
    fix = lambda t: t.replace("Arez", "Erez").replace("Wiesman", "Wesemann").replace("Weisman", "Wesemann").replace("Hyches", "Hutchins")
    for x in segs: x["t"] = fix(x["t"])
    paras, cur, start = [], [], 0
    for s in segs:
        if not cur: start = s["s"]
        cur.append(s["t"])
        if s["e"] - start >= 55:
            paras.append((start, " ".join(cur))); cur = []
    if cur: paras.append((start, " ".join(cur)))
    ts = lambda x: f"{int(x//60)}:{int(x%60):02d}"
    body = "\n".join(f'<p><span class="ts">[{ts(t)}]</span> {e(tx)}</p>' for t, tx in paras)
    return f'''<details class="tx" data-show="{key}"><summary>Read the full transcript</summary><div class="tx-body"><p class="tx-note">Automatic transcript of the episode audio. It may contain small errors, and speakers are not labelled. Listen to the original for the exact words.</p>{body}</div></details>'''


def reels_for(key):
    return [r for r in REELS if r["group"] == key and os.path.exists(os.path.join(ROOT, "assets/podcasts/reels", r["code"] + ".mp4"))]


def card(i, k):
    s = SHOWS[k]; feat = " feat" if i == 0 else ""
    live = '<span class="pc-live">Lucid on air</span>' if k in EP or k in SPONSOR_EPS else ""
    url = f"/podcasts/{SLUG[k]}/"
    return f'''<article class="pc{feat}" style="--c:{s['color']}">
<img src="/assets/podcasts/{k}.webp" alt="{e(NAME[k])} cover art" width="600" height="600" loading="{"eager" if i < 2 else "lazy"}" decoding="async">
<a class="pc-link" href="{url}" aria-label="{e(NAME[k])}: Lucid episodes, clips and transcript"></a>
<div class="pc-top"><span class="pc-tag">{e(TAG[k])}</span>{live}</div>
<div class="pc-body"><h3>{e(NAME[k])}</h3><p class="pc-host">with {e(HOST[k])}</p><p class="pc-blurb">{e(BLURB[k])}</p>
<div class="pc-meta"><span class="pc-chip">{s['eps']} episodes</span><a class="pc-go" href="{url}">Open</a></div></div>
</article>'''


def player(ep, k):
    if not SHOWS[k].get("lucid_eps"): return ""
    mp3 = SHOWS[k]["lucid_eps"][0]["mp3"]
    fb = ep.get("apple") or ep.get("page") or SHOWS[k]["apple"]
    return f'<div class="pl" data-src="{e(mp3)}" data-fallback="{e(fb)}"><button type="button" aria-label="Play"><svg class="ic-play" viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg><svg class="ic-pause" viewBox="0 0 24 24"><path d="M6 5h4v14H6zM14 5h4v14h-4z"/></svg></button><input type="range" min="0" max="1000" value="0" aria-label="Seek"><span class="t">Play episode</span></div>'


def show_page(head, foot, k):
    s = SHOWS[k]; name = NAME[k]; slug = SLUG[k]; path = f"/podcasts/{slug}/"
    rel_tag, rel_txt = RELATION[k]; ep = EP.get(k); c = CONTENT.get(k, {}); clips = reels_for(k)
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Lucid", "item": SITE + "/"},
              {"@type": "ListItem", "position": 2, "name": "Podcasts", "item": SITE + "/podcasts/"},
              {"@type": "ListItem", "position": 3, "name": name, "item": SITE + path}]},
          {"@context": "https://schema.org", "@type": "PodcastSeries", "name": name, "url": SITE + path, "sameAs": [s["apple"]],
           "image": SITE + f"/assets/podcasts/{k}.webp", "description": ABOUT[k][0], "author": {"@type": "Person", "name": HOST[k]}}]
    if ep:
        node = {"@context": "https://schema.org", "@type": "PodcastEpisode", "name": ep["title"], "datePublished": ep["iso"],
                "url": ep.get("apple") or ep.get("page"), "partOfSeries": {"@type": "PodcastSeries", "name": name, "url": SITE + path},
                "description": (c.get("summary") or [rel_txt])[0]}
        ld.append(node)
    for r in clips[:10]:
        ld.append({"@context": "https://schema.org", "@type": "VideoObject", "name": reel_hook(r["caption"]), "description": clean_caption(r["caption"])[:300] or reel_hook(r["caption"]),
                   "thumbnailUrl": SITE + f"/assets/podcasts/reels/{r['code']}.webp", "contentUrl": SITE + f"/assets/podcasts/reels/{r['code']}.mp4", "uploadDate": r["date"]})
    title = f"{name}: Lucid Episode, Clips and Transcript | Lucid" if ep else f"{name} and Lucid | Podcast Partner"
    h = meta(head, title, (f"{name} with {HOST[k]}. " + rel_txt)[:300], path, f"/assets/podcasts/{k}.webp", ld)
    about = "".join(f"<p>{e(p)}</p>" for p in ABOUT[k])
    facts = f'<ul class="facts"><li><span>Host</span>{e(HOST[k])}</li><li><span>Audience</span>{e(TAG[k])}</li><li><span>Episodes</span>{s["eps"]} on Apple Podcasts</li><li><span>Lucid is</span>{e(rel_tag)}</li></ul>'
    listen = [f'<a class="btn btn-primary" href="{e(s["apple"])}" target="_blank" rel="noopener">Listen on Apple Podcasts</a>']
    if s.get("site"): listen.append(f'<a class="btn btn-ghost" href="{e(s["site"])}" target="_blank" rel="noopener">Visit the show</a>')
    sec_ep = ""
    if ep:
        links = []
        for lab, key in (("Apple Podcasts", "apple"), ("Spotify", "spotify"), ("Episode page", "page")):
            if ep.get(key): links.append(f'<a href="{e(ep[key])}" target="_blank" rel="noopener">{lab}</a>')
        if ep.get("yt"): links.append(f'<a href="https://www.youtube.com/watch?v={ep["yt"]}" target="_blank" rel="noopener">YouTube</a>')
        media = ""
        if ep.get("yt"):
            media = f'<button class="ep-vid" data-yt="{ep["yt"]}" aria-label="Play video: {e(ep["title"])}" style="background-image:url(https://i.ytimg.com/vi/{ep["yt"]}/hqdefault.jpg)"><span class="pbtn">{PLAY}</span></button>'
        summ = "".join(f"<p>{e(p)}</p>" for p in c.get("summary", []))
        take = ('<h3>What we cover</h3><ul class="take">' + "".join(f"<li>{e(t)}</li>" for t in c["takeaways"]) + "</ul>") if c.get("takeaways") else ""
        sec_ep = f'''<section class="pod-sec" id="episode"><div class="pod-wrap narrow"><h2>The episode with Lucid</h2>
<div class="ep-card"><p class="ep-show">{e(name)} &middot; {e(ep["pretty"])}</p><h3 class="ep-title">{e(ep["title"])}</h3><p class="ep-date">Guests: {e(ep["guests"])}</p>
{media}{player(ep, k)}<div class="ep-links">{"".join(links)}</div></div>
<div class="prose">{summ}{take}</div></div></section>'''
    elif k in SPONSOR_EPS:
        li = "".join(f'<li><a href="{e(u)}" target="_blank" rel="noopener">{e(t)}</a> <span>{e(d)}</span></li>' for t, d, u in SPONSOR_EPS[k])
        sec_ep = f'<section class="pod-sec" id="episode"><div class="pod-wrap narrow"><h2>Episodes that feature Lucid</h2><p class="pod-note">Recent episodes where the host talks about Lucid.</p><ul class="spons">{li}</ul></div></section>'
    sec_clips = ""
    if clips:
        sec_clips = f'<section class="pod-sec" id="clips"><div class="pod-wrap"><h2>Clips from the conversation</h2><p class="pod-note">Short video clips of the key moments, also shared on Instagram and LinkedIn. Press play to watch here.</p><div class="clips">{"".join(clip_html(r) for r in clips[:8])}</div>{("<details class='more-clips'><summary>Show " + str(len(clips)-8) + " more clips</summary><div class='clips'>" + "".join(clip_html(r) for r in clips[8:]) + "</div></details>") if len(clips) > 8 else ""}</div></section>'
    soc = ""
    if SOCIAL.get(k):
        soc = '<p class="pod-note" style="margin-top:22px">Also shared on social:</p><ul class="spons">' + "".join(f'<li><a href="{e(u)}" target="_blank" rel="noopener">{e(l)}</a></li>' for l, u in SOCIAL[k]) + "</ul>"
        sec_clips = sec_clips.replace("</div></section>", soc + "</div></section>") if sec_clips else f'<section class="pod-sec"><div class="pod-wrap narrow">{soc}</div></section>'
    t = transcript_html(k)
    sec_tx = f'<section class="pod-sec" id="transcript"><div class="pod-wrap narrow"><h2>Transcript</h2>{t}</div></section>' if t else ""
    others = "".join(f'<a class="more" href="/podcasts/{SLUG[o]}/"><img src="/assets/podcasts/{o}.webp" alt="" width="64" height="64" loading="lazy"><span>{e(NAME[o])}</span></a>' for o in ORDER if o != k)
    main = f'''<main>
<section class="show-hero"><div class="pod-wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Lucid</a> / <a href="/podcasts/">Podcasts</a> / <span>{e(name)}</span></nav>
<div class="sh-grid"><img class="sh-art" src="/assets/podcasts/{k}.webp" alt="{e(name)} cover art" width="600" height="600" decoding="async">
<div><span class="spec-eyebrow">{e(TAG[k])}</span><h1>{e(name)}</h1><p class="sh-host">with {e(HOST[k])}</p><p class="sh-rel"><b>{e(rel_tag)}.</b> {e(rel_txt)}</p><div class="sh-cta">{"".join(listen)}</div></div></div></div></section>
<section class="pod-sec"><div class="pod-wrap narrow"><h2>About {e(name)}</h2><div class="prose">{about}</div>{facts}</div></section>
{sec_ep}{sec_clips}{sec_tx}
<section class="pod-sec"><div class="pod-wrap"><h2>More podcasts we work with</h2><div class="mores">{others}</div></div></section>
<section class="spec-cta"><div class="wrap"><h2>Questions about your <span class="grad">practice finances</span>?</h2><p>Talk with the Lucid team. No pressure, no jargon.</p><div class="spec-hero-cta"><a href="https://lucid.now/book" class="btn btn-primary">Book a free call</a></div></div></section>
</main>'''
    return h.replace("@@STYLE@@", CSS) + main + foot.replace('<script src="/script.js', JS + '\n<script src="/script.js', 1)


def hub_page(head, foot):
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Podcasts featuring Lucid", "url": SITE + "/podcasts/",
           "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/podcasts/{SLUG[k]}/", "name": NAME[k]} for i, k in enumerate(ORDER)]}}]
    h = meta(head, "Podcasts Featuring Lucid: Episodes, Clips and Transcripts | Lucid",
             "Podcasts Lucid has partnered with and appeared on for medical, dental and therapy practice owners. Listen to episodes, watch clips and read transcripts.", "/podcasts/", ld=ld)
    cards = [card(i, k) for i, k in enumerate(ORDER)]
    cards.append('<article class="pc cta"><div class="in"><h3>Host a show for practice owners?</h3><p>Partner with Lucid, get a tracked link, a live dashboard and promotion for every episode.</p><a class="btn btn-lg" href="/affiliates/">Become a partner</a></div></article>')
    feat = [r for k in ("restingstitchface", "chrishutchins", "danielwesemann") for r in reels_for(k)[:2]]
    featured = "".join(clip_html(r) for r in feat)
    topics = "".join(f"<li><h3>{e(t)}</h3><p>{e(d)}</p></li>" for t, d in TOPICS)
    main = f'''<main>
<section class="spec-hero"><div class="wrap">
<span class="spec-eyebrow">Podcasts</span>
<h1>Where you can <span class="grad">hear Lucid</span></h1>
<p class="spec-sub">We partner with the shows medical, dental and therapy practice owners already trust. Tune in, or hear Tomer and Erez on air.</p>
</div></section>
<section class="pod-sec"><div class="pod-wrap narrow"><div class="prose">
<p>Lucid is a bookkeeping, tax and CFO team built for healthcare practices, powered by AI and backed by real accountants. Podcasts are where practice owners already learn how to run a better business, so we show up on the shows they listen to: as a guest, as a sponsor and as a partner.</p>
<p>Each show below has its own page with the episode we appeared on, short video clips, links to listen and a full transcript. If you are a therapist, dentist, physician or practice manager, start with the show closest to your specialty.</p></div></div></section>
<section class="pod-sec"><div class="pod-wrap"><h2>Our podcast partners</h2><p class="pod-note">Eleven shows, ordered by reach and catalog size. Open a card for episodes, clips and the transcript.</p>
<div class="pod-grid">
{chr(10).join(cards)}
</div></div></section>
<section class="pod-sec"><div class="pod-wrap"><h2>What we talk about on air</h2><p class="pod-note">The same six ideas come up in every conversation.</p><ul class="topics">{topics}</ul></div></section>
<section class="pod-sec" id="clips"><div class="pod-wrap"><h2>Latest clips</h2><p class="pod-note">Short videos from our podcast conversations. Press play to watch here.</p><div class="clips">{featured}</div></div></section>
<section class="spec-cta"><div class="wrap"><h2>Questions about your <span class="grad">practice finances</span>?</h2><p>Talk with the Lucid team. No pressure, no jargon.</p><div class="spec-hero-cta"><a href="https://lucid.now/book" class="btn btn-primary">Book a free call</a></div></div></section>
</main>'''
    return h.replace("@@STYLE@@", CSS) + main + foot.replace('<script src="/script.js', JS + '\n<script src="/script.js', 1)


def affiliates_page(head, foot):
    h = meta(head, "Lucid Partner and Affiliate Program | Lucid",
             "Earn by introducing practice owners you trust to Lucid. Tracked link, live dashboard and promotion from the Lucid team.", "/affiliates/")
    wall = "\n".join(f'<a class="aff-tile" href="/podcasts/{SLUG[k]}/" aria-label="{e(NAME[k])}"><img src="/assets/podcasts/{k}.webp" alt="{e(NAME[k])}" width="300" height="300" loading="lazy"></a>' for k in ORDER)
    main = f'''<main>
<section class="spec-hero"><div class="wrap">
<span class="spec-eyebrow">Partner program</span>
<h1>Introduce Lucid. <span class="grad">Get rewarded.</span></h1>
<p class="spec-sub">You already advise practice owners you care about. Point them to a finance team built for their practice, and earn a finder fee for every client who joins.</p>
<div class="spec-hero-cta"><a href="{CAL}" class="btn btn-primary btn-lg">Book a partner call</a></div>
</div></section>
<section class="pod-sec"><div class="pod-wrap"><h2>How it works</h2><p class="pod-note">Three steps. No inventory and no selling on your side.</p>
<div class="aff-steps">
<div class="aff-step"><div class="n">1</div><h3>Say hello</h3><p>Book a short call with Tomer. We learn about your audience and agree how you want to share Lucid.</p></div>
<div class="aff-step"><div class="n">2</div><h3>Share your link</h3><p>You get a personal tracking link and a custom page for your audience. Mention us in an episode, a post or an email.</p></div>
<div class="aff-step"><div class="n">3</div><h3>Earn per client</h3><p>When someone you introduced becomes a Lucid client, you earn a finder fee. Track every click and signup live.</p></div>
</div></div></section>
<section class="pod-sec"><div class="pod-wrap"><h2>What partners get</h2><p class="pod-note">We treat partners like part of the team.</p>
<div class="aff-perks">
<div class="aff-perk"><h3>A personal tracking link</h3><p>Every visit and signup is attributed to you automatically.</p></div>
<div class="aff-perk"><h3>A live dashboard</h3><p>See clicks, leads and results in real time, any day.</p></div>
<div class="aff-perk"><h3>Promotion from us</h3><p>We post and tag your episodes and share your show with our audience.</p></div>
<div class="aff-perk"><h3>A partner page</h3><p>A dedicated Lucid page built for your listeners, with your name on it.</p></div>
</div></div></section>
<section class="pod-sec"><div class="pod-wrap"><h2>Who it is for</h2><p class="pod-note">Anyone with the trust of practice owners.</p>
<ul class="aff-who"><li>Podcast hosts</li><li>Community and group owners</li><li>Practice consultants</li><li>Coaches</li><li>Newsletter writers</li><li>Industry associations</li></ul></div></section>
<section class="pod-sec"><div class="pod-wrap"><h2>In good company</h2><p class="pod-note">Podcast hosts already partnering with Lucid. <a href="/podcasts/" style="color:#7c3aed;font-weight:700">See all podcasts</a></p>
<div class="aff-wall">
{wall}
</div></div></section>
<section class="pod-sec"><div class="pod-wrap"><h2>Questions</h2>
<div class="aff-faq">
<details><summary>Who can join?</summary><p>Anyone who serves medical, dental, therapy or other healthcare practice owners and wants to recommend a finance partner they can stand behind.</p></details>
<details><summary>How much is the finder fee?</summary><p>It depends on the partnership. We share the details on your partner call, before you promote anything.</p></details>
<details><summary>Do I have to disclose the partnership?</summary><p>Yes. Be open that you may earn a fee when someone joins Lucid. We provide simple wording you can use in episodes and posts.</p></details>
<details><summary>What will Lucid promote?</summary><p>We share your episodes and posts with our audience and tag you, so your show grows too.</p></details>
</div></div></section>
<section class="spec-cta"><div class="wrap"><h2>Ready to become a <span class="grad">partner</span>?</h2><p>A 30 minute call is all it takes to get started.</p><div class="spec-hero-cta"><a href="{CAL}" class="btn btn-primary">Book a partner call</a></div></div></section>
</main>'''
    return h.replace("@@STYLE@@", CSS) + main + foot


if __name__ == "__main__":
    head, foot = shell()
    jobs = [("podcasts/index.html", hub_page(head, foot)), ("affiliates/index.html", affiliates_page(head, foot))]
    for k in ORDER:
        jobs.append((f"podcasts/{SLUG[k]}/index.html", show_page(head, foot, k)))
    for path, out in jobs:
        os.makedirs(os.path.join(ROOT, os.path.dirname(path)), exist_ok=True)
        open(os.path.join(ROOT, path), "w", encoding="utf8").write(out)
        print("wrote", path, len(out))

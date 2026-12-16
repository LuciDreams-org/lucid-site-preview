#!/usr/bin/env python3
"""Builds /podcasts/index.html and /affiliates/index.html.
Source of truth: podcasts-data.json (+ the PODCAST_COPY / REELS tables below).
Shell (head tracking, promo banner, nav, footer) is taken from resources/index.html so site-wide
partials stay in sync; re-run after editing, then ./build.sh re-injects tracking/banner as usual.
Run: python3 build_podcasts.py
"""
import json, re, html, os

ROOT = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(ROOT, "podcasts-data.json")))
SHOWS, ORDER = D["shows"], D["order"]
BOOK = "https://calendly.com/tomerlankri/30min"
CAL = BOOK + "?utm_source=lucid-site&utm_medium=partners-page"

# Per-show copy. Audience wording comes from partner_audience_profiles.json, never invented stats.
COPY = {
    "joesanok": ("Therapy and counseling", "Joe Sanok", "The business of running a therapy practice, from one of the biggest voices in private practice."),
    "donpelto": ("Podiatry", "Don Pelto, DPM", "Practice growth for established podiatry owners, with a catalog of 900+ episodes."),
    "mommydentist": ("Dentistry", "Dr. Grace Yum", "Dentist moms building businesses and lives they love."),
    "elishaslee": ("Counseling", "Elisha Lee", "Counseling and honest conversations on healing, trauma and burnout."),
    "carolynsolo": ("EMDR therapists", "Carolyn Solo", "Business coaching for EMDR therapists and therapist parents."),
    "ymyhealth": ("Wellness", "Melissa Schenkman and Julie Woon", "Wellness and healthcare insights, by millennials for millennials."),
    "anishdesai": ("Physician founders", "Dr. Anish Desai", "Physicians who feel like underdogs, building businesses and health tech."),
    "restingstitchface": ("Women in medicine", "Dr. Erin Sheffield and Dr. Sarah Harding", "Two oral surgeons on careers, burnout, parenting and practice life."),
    "stephenlewellis": ("Dermatology", "Dr. Stephen Lewellis", "Physicians who want to own their practice, direct-pay models included."),
    "danielwesemann": ("Psychiatric NPs", "Dan Wesemann, DNP", "Psychiatric-mental health NPs and the business of independent practice."),
    "chrishutchins": ("Healthcare AI", "Chris Hutchins", "AI strategy, governance and ethics for healthcare leaders."),
}
NAME = {  # clean display names (Apple titles carry SEO suffixes)
    "joesanok": "The Practice of the Practice", "donpelto": "Podiatry Practice Mastery",
    "mommydentist": "Mommy Dentists in Business", "elishaslee": "Elisha's Space",
    "carolynsolo": "Future Template Parent", "ymyhealth": "The YMyHealth Podcast",
    "anishdesai": "The Underdog Physician", "restingstitchface": "The Resting Stitch Face Podcast",
    "stephenlewellis": "Above & Beyond Dermatology", "danielwesemann": "Peplau's Ghost",
    "chrishutchins": "The Signal Room",
}
YT = {"chrishutchins": "eyigVLL9ClE"}
# Verified Resting Stitch Face reels (productType=clips) whose captions feature Tomer/Erez. IG /p/<id>/embed works for reels.
REELS = [
    ("De4FXFpk4Wr", "We invited the Lucid brothers on", "Two sons of CPAs, two dentists, and a debate about tech bros.", "Oct 24"),
    ("De2UjoLDY2j", "Would you trust AI with your money?", "Erez on why trained AI beats guesswork.", "Oct 23"),
    ("De9BSPaAcYg", "Bank reconciliation, anyone?", "Tomer and Erez on the headache nobody talks about.", "Oct 26"),
    ("De_mBVrifon", "Revenue is not profit", "Erez on the real problem for doctors: visibility.", "Oct 27"),
]


def e(s):
    return html.escape(s or "", quote=True)


def shell():
    src = open(os.path.join(ROOT, "resources/index.html"), encoding="utf8").read()
    # drop page-specific style blocks (everything between the styles.css link and </head>)
    src = re.sub(r'(<link rel="stylesheet" href="/styles\.css[^>]*>)\s*<style>.*?</head>', r"\1\n@@STYLE@@\n</head>", src, flags=re.S)
    assert "@@STYLE@@" in src
    head, rest = src.split("<main>", 1)
    _, foot = rest.split("</main>", 1)
    if "/podcasts/" not in foot:
      foot = foot.replace('<li><a href="/resources/">Resources</a></li></ul></div>',
                        '<li><a href="/resources/">Resources</a></li><li><a href="/podcasts/">Podcasts</a></li><li><a href="/affiliates/">Affiliates</a></li></ul></div>')
    assert "/podcasts/" in foot
    return head, foot


def meta(head, title, desc, path):
    head = re.sub(r"<title>.*?</title>", f"<title>{e(title)}</title>", head)
    head = re.sub(r'(<meta name="description" content=")[^"]*"', rf'\g<1>{e(desc)}"', head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*"', rf'\g<1>https://www.lucid.now{path}"', head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*"', rf'\g<1>{e(title)}"', head)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*"', rf'\g<1>{e(desc)}"', head)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*"', rf'\g<1>https://www.lucid.now{path}"', head)
    return head


CSS = """<style>
.pod-wrap{max-width:1240px;margin:0 auto;padding:0 24px}
.pod-sec{padding:34px 0 10px}
.pod-sec h2{font-size:clamp(1.6rem,3vw,2.3rem);margin:0 0 8px}
.pod-note{color:#55627a;margin:0 0 26px;font-size:1.05rem;max-width:680px}
.pod-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:22px;grid-auto-flow:dense}
.pc{--c:#7c3aed;position:relative;border-radius:28px;overflow:hidden;aspect-ratio:4/5;background:#1b1340;isolation:isolate;box-shadow:0 26px 46px -22px color-mix(in srgb,var(--c) 70%,transparent),0 2px 8px rgba(11,37,69,.08);transition:transform .35s cubic-bezier(.2,.8,.2,1),box-shadow .35s}
.pc:hover{transform:translateY(-6px);box-shadow:0 36px 60px -22px color-mix(in srgb,var(--c) 85%,transparent),0 2px 8px rgba(11,37,69,.1)}
.pc>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-2;transition:transform .6s cubic-bezier(.2,.8,.2,1)}
.pc:hover>img{transform:scale(1.06)}
.pc::after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(15,10,40,0) 30%,rgba(15,10,40,.55) 58%,rgba(15,10,40,.94) 100%)}
.pc-top{position:absolute;top:16px;left:16px;right:16px;display:flex;justify-content:space-between;gap:8px;align-items:flex-start}
.pc-tag{min-width:0;max-width:100%;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;background:rgba(255,255,255,.88);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);color:#4c1d95;font-size:.72rem;font-weight:800;letter-spacing:.06em;text-transform:uppercase;border-radius:999px;padding:6px 12px}
.pc-live{flex:none;background:linear-gradient(100deg,#f0409c,#7c3aed);color:#fff;font-size:.72rem;font-weight:800;border-radius:999px;padding:6px 12px;box-shadow:0 8px 18px -6px rgba(124,58,237,.7);white-space:nowrap}
.pc-body{position:absolute;left:0;right:0;bottom:0;padding:22px 20px 20px;color:#fff}
.pc-body h3{color:#fff;font-size:1.28rem;line-height:1.15;margin:0 0 4px;letter-spacing:-.02em}
.pc-host{color:rgba(255,255,255,.8);font-size:.88rem;margin:0 0 10px;font-weight:500}
.pc-blurb{display:none;color:rgba(255,255,255,.88);font-size:1rem;margin:0 0 14px;max-width:46ch}
.pc-meta{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.pc-chip{background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.28);color:#fff;font-size:.78rem;font-weight:700;border-radius:999px;padding:6px 12px;backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px)}
.pc-go{margin-left:auto;background:#fff;color:#4c1d95;font-weight:800;font-size:.85rem;border-radius:999px;padding:9px 16px;box-shadow:0 10px 20px -8px rgba(0,0,0,.5);transition:transform .2s}
.pc-go:hover{transform:scale(1.05)}
.pc-link{position:absolute;inset:0;z-index:1;border-radius:28px}
.pc-link:focus-visible{outline:4px solid #fff;outline-offset:-6px}
.pc-body a.pc-go,.pc-top *{position:relative;z-index:2}
.pc.feat{grid-column:span 2;grid-row:span 2;aspect-ratio:auto}
.pc.feat .pc-body{padding:34px 32px 30px}
.pc.feat h3{font-size:clamp(1.8rem,3vw,2.5rem)}
.pc.feat .pc-blurb{display:block}
.pc.feat .pc-host{font-size:1rem}
.pc.cta{background:linear-gradient(135deg,#7c3aed,#f0409c);display:flex;align-items:center;justify-content:center;text-align:center;grid-column:span 2;aspect-ratio:auto;min-height:260px;box-shadow:0 26px 46px -22px rgba(124,58,237,.75)}
.pc.cta::after{display:none}
.pc.cta .in{padding:28px;color:#fff;max-width:420px}
.pc.cta h3{color:#fff;font-size:1.7rem;margin:0 0 10px}
.pc.cta p{color:rgba(255,255,255,.92);margin:0 0 18px}
.pc.cta .btn{background:#fff;color:#6d28d9}
.pod-ep-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:20px}
.ep{display:flex;flex-direction:column;gap:16px;background:#fff;border:1px solid #e4defa;border-radius:26px;padding:20px;box-shadow:0 18px 40px -26px rgba(124,58,237,.45)}
.ep.vid{grid-column:1/-1;display:grid;grid-template-columns:1.15fr 1fr;grid-template-areas:'v h' 'v p' 'v l';column-gap:28px;align-items:center}.ep.vid .ep-vid{grid-area:v}.ep.vid .ep-head{grid-area:h}.ep.vid .pl{grid-area:p}.ep.vid .ep-links{grid-area:l}
.ep-head{display:flex;gap:16px;align-items:center}
.ep-art{width:92px;height:92px;border-radius:20px;object-fit:cover;flex:none;box-shadow:0 12px 24px -12px rgba(11,37,69,.5)}
.ep-show{font-size:.74rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:#7c3aed;margin:0 0 4px}
.ep h3{font-size:1.1rem;line-height:1.25;margin:0 0 4px;color:#0b2545}
.ep-date{font-size:.85rem;color:#55627a;margin:0}
.pl{display:flex;align-items:center;gap:14px;background:#f5f3ff;border-radius:999px;padding:8px 16px 8px 8px}
.pl button{width:46px;height:46px;border-radius:50%;border:0;cursor:pointer;color:#fff;background:linear-gradient(135deg,#f0409c,#7c3aed);display:grid;place-items:center;flex:none;box-shadow:0 10px 18px -8px rgba(124,58,237,.8);transition:transform .15s}
.pl button:hover{transform:scale(1.07)}
.pl button:focus-visible{outline:3px solid #0b2545;outline-offset:2px}
.pl svg{width:18px;height:18px;fill:#fff}
.pl .ic-pause{display:none}
.pl.on .ic-play{display:none}.pl.on .ic-pause{display:block}
.pl input[type=range]{flex:1;min-width:0;accent-color:#7c3aed;height:6px}
.pl .t{font-size:.8rem;font-weight:700;color:#4c1d95;font-variant-numeric:tabular-nums;white-space:nowrap}
.ep-vid{position:relative;border:0;padding:0;cursor:pointer;border-radius:20px;overflow:hidden;aspect-ratio:16/9;background:#0b2545 center/cover no-repeat;width:100%;display:block}
.ep-vid::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 50%,rgba(15,10,40,.55))}
.ep-vid .pbtn{position:absolute;z-index:1;inset:0;margin:auto;width:68px;height:68px;border-radius:50%;background:linear-gradient(135deg,#f0409c,#7c3aed);display:grid;place-items:center;box-shadow:0 14px 28px -8px rgba(124,58,237,.9)}
.ep-vid .pbtn svg{width:26px;height:26px;fill:#fff;margin-left:3px}
.ep-vid iframe{position:absolute;inset:0;width:100%;height:100%;border:0;z-index:2}
.ep-links{display:flex;gap:10px;flex-wrap:wrap}
.ep-links a{font-size:.85rem;font-weight:700;color:#6d28d9;border:1px solid #e4defa;border-radius:999px;padding:7px 14px;background:#fff}
.ep-links a:hover{border-color:#7c3aed;background:#f5f3ff}
.reels{display:grid;grid-template-columns:repeat(4,1fr);gap:18px}
.reel{position:relative;aspect-ratio:9/16;border-radius:26px;overflow:hidden;border:0;padding:0;cursor:pointer;text-align:left;color:#fff;background:linear-gradient(160deg,#7c3aed 0%,#c026d3 55%,#f0409c 100%);box-shadow:0 26px 46px -24px rgba(192,38,211,.8);transition:transform .3s}
.reel:hover{transform:translateY(-5px)}
.reel:focus-visible{outline:4px solid #0b2545;outline-offset:3px}
.reel .r-in{position:absolute;inset:0;padding:22px 18px;display:flex;flex-direction:column;justify-content:flex-end;gap:8px}
.reel .r-ig{position:absolute;top:16px;left:16px;font-size:.72rem;font-weight:800;background:rgba(255,255,255,.2);border:1px solid rgba(255,255,255,.35);border-radius:999px;padding:6px 12px}
.reel .r-av{position:absolute;top:10px;right:14px;width:34px;height:34px;border-radius:50%;border:2px solid #fff;object-fit:cover}
.reel .r-play{position:absolute;inset:0;margin:auto;width:64px;height:64px;border-radius:50%;background:rgba(255,255,255,.95);display:grid;place-items:center;box-shadow:0 14px 28px -8px rgba(0,0,0,.4)}
.reel .r-play svg{width:24px;height:24px;fill:#7c3aed;margin-left:3px}
.reel h3{color:#fff;font-size:1.15rem;line-height:1.2;margin:0}
.reel p{margin:0;font-size:.85rem;color:rgba(255,255,255,.9)}
.reel small{font-size:.76rem;color:rgba(255,255,255,.8);font-weight:600}
.reel.live{background:#fff;cursor:default}
.reel.live iframe{position:absolute;inset:0;width:100%;height:100%;border:0;background:#fff}
@media(max-width:1100px){.pod-grid{grid-template-columns:repeat(3,1fr)}.pc.cta{grid-column:span 1;grid-row:span 1;aspect-ratio:4/5}.reels{grid-template-columns:repeat(4,1fr)}}
@media(max-width:820px){.ep.vid{display:flex}.pod-grid{grid-template-columns:repeat(2,1fr);gap:14px}.pc.cta{grid-column:span 2;aspect-ratio:auto}.pod-ep-grid{grid-template-columns:1fr}.pc{border-radius:22px}.pc-body{padding:16px 14px 14px}.pc-body h3{font-size:1.05rem}.pc-go{padding:8px 13px}.pc-top{top:12px;left:12px;right:12px}
.reels{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;gap:14px;margin:0 -24px;padding:6px 24px 22px;scrollbar-width:none}.reels::-webkit-scrollbar{display:none}.reel{flex:0 0 68%;max-width:280px;scroll-snap-align:center}}
@media(max-width:520px){.pod-wrap{padding:0 16px}.pod-grid{grid-template-columns:1fr;gap:16px}.pc{aspect-ratio:1/1.12;border-radius:26px}.pc.feat{grid-column:span 1;grid-row:span 1;aspect-ratio:1/1.25}.pc.feat .pc-body{padding:20px 18px}.pc.cta{grid-column:span 1;aspect-ratio:auto}.pc-body h3{font-size:1.25rem}.pc-blurb{display:block;font-size:.92rem;margin-bottom:12px}.ep-art{width:72px;height:72px;border-radius:16px}.reels{margin:0 -16px;padding:6px 16px 22px}}
@media(prefers-reduced-motion:reduce){.pc,.pc>img,.reel{transition:none}.pc:hover,.pc:hover>img,.reel:hover{transform:none}}
.aff-steps{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;margin-top:8px}
.aff-step{background:#fff;border:1px solid #e4defa;border-radius:26px;padding:28px 26px;box-shadow:0 18px 40px -28px rgba(124,58,237,.5)}
.aff-step .n{width:46px;height:46px;border-radius:50%;background:linear-gradient(135deg,#f0409c,#7c3aed);color:#fff;font-weight:800;display:grid;place-items:center;margin-bottom:16px;box-shadow:0 12px 22px -10px rgba(124,58,237,.8)}
.aff-step h3{font-size:1.2rem;margin:0 0 8px}.aff-step p{color:#55627a;margin:0}
.aff-perks{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
.aff-perk{background:linear-gradient(160deg,#f5f3ff,#fff);border:1px solid #e4defa;border-radius:22px;padding:22px}
.aff-perk h3{font-size:1.02rem;margin:0 0 6px}.aff-perk p{margin:0;color:#55627a;font-size:.93rem}
.aff-who{display:flex;flex-wrap:wrap;gap:10px;margin:0;padding:0;list-style:none}
.aff-who li{background:#fff;border:1px solid #e4defa;border-radius:999px;padding:10px 18px;font-weight:700;color:#4c1d95;box-shadow:0 8px 18px -12px rgba(124,58,237,.5)}
.aff-wall{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:16px}
.aff-tile{display:block;border-radius:22px;overflow:hidden;position:relative;aspect-ratio:1/1;box-shadow:0 16px 30px -18px rgba(11,37,69,.6);transition:transform .25s}
.aff-tile:hover{transform:translateY(-4px)}
.aff-tile img{width:100%;height:100%;object-fit:cover}
.aff-tile span{position:absolute;left:0;right:0;bottom:0;padding:26px 10px 10px;color:#fff;font-weight:700;font-size:.8rem;line-height:1.2;background:linear-gradient(180deg,transparent,rgba(15,10,40,.9))}
.aff-faq{max-width:780px}
.aff-faq details{border-bottom:1px solid #e4defa;padding:18px 0}
.aff-faq summary{font-weight:700;color:#0b2545;cursor:pointer;list-style:none;display:flex;justify-content:space-between;gap:16px;font-size:1.05rem}
.aff-faq summary::-webkit-details-marker{display:none}
.aff-faq summary::after{content:"+";font-size:1.5rem;color:#7c3aed;font-weight:400}
.aff-faq details[open] summary::after{content:"-"}
.aff-faq p{margin:12px 0 0;color:#55627a}
@media(max-width:1100px){.aff-perks{grid-template-columns:repeat(2,1fr)}}
@media(max-width:820px){.aff-steps{grid-template-columns:1fr}.aff-perks{grid-template-columns:1fr}}
</style>"""

JS = """<script>
(function(){
function fmt(s){if(!isFinite(s))return'0:00';var m=Math.floor(s/60),x=Math.floor(s%60);return m+':'+(x<10?'0':'')+x}
var cur=null;
document.querySelectorAll('.pl').forEach(function(pl){
  var a=new Audio();a.preload='none';a.src=pl.dataset.src;
  var b=pl.querySelector('button'),r=pl.querySelector('input'),t=pl.querySelector('.t');
  b.addEventListener('click',function(){
    if(pl.dataset.failed){window.open(pl.dataset.fallback||pl.dataset.src,'_blank','noopener');return}if(a.paused){if(cur&&cur!==a)cur.pause();cur=a;a.play().catch(function(){window.open(pl.dataset.fallback||pl.dataset.src,'_blank','noopener')})}else a.pause();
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
document.querySelectorAll('.reel[data-ig]').forEach(function(rl){
  rl.addEventListener('click',function(){
    if(rl.classList.contains('live'))return;
    var f=document.createElement('iframe');f.src='https://www.instagram.com/p/'+rl.dataset.ig+'/embed/';f.loading='lazy';f.allowFullscreen=true;f.title='Instagram reel';f.setAttribute('scrolling','no');
    rl.innerHTML='';rl.classList.add('live');rl.appendChild(f);
  });
});
})();
</script>"""

PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>'


def card(i, k):
    s = SHOWS[k]
    tag, host, blurb = COPY[k]
    feat = " feat" if i == 0 else ""
    live = ""
    if s.get("lucid_eps"):
        live = '<span class="pc-live">Lucid on air</span>'
    img = f'/assets/podcasts/{k}.webp'
    loading = "eager" if i < 2 else "lazy"
    link = s["apple"]
    return f'''<article class="pc{feat}" style="--c:{s['color']}">
<img src="{img}" alt="{e(NAME[k])} cover art" width="600" height="600" loading="{loading}" decoding="async">
<a class="pc-link" href="{e(link)}" target="_blank" rel="noopener" aria-label="Listen to {e(NAME[k])} on Apple Podcasts"></a>
<div class="pc-top"><span class="pc-tag">{e(tag)}</span>{live}</div>
<div class="pc-body"><h3>{e(NAME[k])}</h3><p class="pc-host">with {e(host)}</p><p class="pc-blurb">{e(blurb)}</p>
<div class="pc-meta"><span class="pc-chip">{s['eps']} episodes</span><a class="pc-go" href="{e(link)}" target="_blank" rel="noopener">Listen</a></div></div>
</article>'''


def episodes():
    out = []
    for k in ORDER:
        s = SHOWS[k]
        for ep in s.get("lucid_eps", []):
            title = re.sub(r"\s*\|.*$", "", ep["title"]) if k != "chrishutchins" else ep["title"]
            if k == "chrishutchins":
                title = "Medical Practice Accounting Without the Blind Spots"
            dd=ep["date"].split(); date=f"{dd[1]} {int(dd[0])}, {dd[2]}"
            if k in YT:
                media = f'<button class="ep-vid" data-yt="{YT[k]}" aria-label="Play video: {e(title)}" style="background-image:url(https://i.ytimg.com/vi/{YT[k]}/hqdefault.jpg)"><span class="pbtn">{PLAY}</span></button>'
            else:
                media = ""
            player = f'<div class="pl" data-src="{e(ep["mp3"])}" data-fallback="{e(s["apple"])}"><button type="button" aria-label="Play"><svg class="ic-play" viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg><svg class="ic-pause" viewBox="0 0 24 24"><path d="M6 5h4v14H6zM14 5h4v14h-4z"/></svg></button><input type="range" min="0" max="1000" value="0" aria-label="Seek"><span class="t">Play episode</span></div>'
            out.append(f'''<article class="ep{" vid" if k in YT else ""}"><div class="ep-head"><img class="ep-art" src="/assets/podcasts/{k}.webp" alt="" width="92" height="92" loading="lazy"><div><p class="ep-show">{e(NAME[k])}</p><h3>{e(title)}</h3><p class="ep-date">{e(date)}</p></div></div>{media}{player}<div class="ep-links"><a href="{e(s['apple'])}" target="_blank" rel="noopener">Apple Podcasts</a></div></article>''')
    return "\n".join(out)


def reels():
    return "\n".join(
        f'''<button type="button" class="reel" data-ig="{i}" aria-label="Play Instagram reel: {e(t)}"><span class="r-ig">Instagram reel</span><img class="r-av" src="/assets/podcasts/restingstitchface.webp" alt="" width="40" height="40" loading="lazy"><span class="r-play">{PLAY}</span><span class="r-in"><h3>{e(t)}</h3><p>{e(d)}</p><small>@restingstitchfacepodcast &middot; {e(dt)}</small></span></button>'''
        for i, t, d, dt in REELS)


def podcasts_page(head, foot):
    h = meta(head, "Podcasts Featuring Lucid | Lucid",
             "The podcasts Lucid has partnered with and appeared on, with full episodes and clips for practice owners.", "/podcasts/")
    cards = [card(i, k) for i, k in enumerate(ORDER)]
    cards.append(f'''<article class="pc cta"><div class="in"><h3>Host a show for practice owners?</h3><p>Partner with Lucid, get a tracked link, a live dashboard and promotion for every episode.</p><a class="btn btn-lg" href="/affiliates/">Become a partner</a></div></article>''')
    main = f'''<main>
<section class="spec-hero"><div class="wrap">
<span class="spec-eyebrow">Podcasts</span>
<h1>Where you can <span class="grad">hear Lucid</span></h1>
<p class="spec-sub">We partner with the shows medical, dental and therapy practice owners already trust. Tune in, or hear Tomer and Erez on air.</p>
</div></section>
<section class="pod-sec"><div class="pod-wrap"><h2>Our podcast partners</h2><p class="pod-note">Eleven shows, ordered by reach and catalog size. Tap a card to listen.</p>
<div class="pod-grid">
{chr(10).join(cards)}
</div></div></section>
<section class="pod-sec" id="on-air"><div class="pod-wrap"><h2>Hear us on air</h2><p class="pod-note">Full episodes featuring the Lucid founders. Press play right here.</p>
<div class="pod-ep-grid">
{episodes()}
</div></div></section>
<section class="pod-sec" id="reels"><div class="pod-wrap"><h2>Watch the clips</h2><p class="pod-note">Short reels from our Resting Stitch Face episode. Tap to play.</p>
<div class="reels">
{reels()}
</div></div></section>
<section class="spec-cta"><div class="wrap"><h2>Questions about your <span class="grad">practice finances</span>?</h2><p>Talk with the Lucid team. No pressure, no jargon.</p><div class="spec-hero-cta"><a href="https://lucid.now/book" class="btn btn-primary">Book a free call</a></div></div></section>
</main>'''
    return h.replace("@@STYLE@@", CSS) + main + foot.replace('<script src="/script.js', JS + '\n<script src="/script.js', 1)


def affiliates_page(head, foot):
    h = meta(head, "Lucid Partner and Affiliate Program | Lucid",
             "Earn by introducing practice owners you trust to Lucid. Tracked link, live dashboard and promotion from the Lucid team.", "/affiliates/")
    wall = "\n".join(f'<a class="aff-tile" href="/podcasts/#on-air" aria-label="{e(NAME[k])}"><img src="/assets/podcasts/{k}.webp" alt="{e(NAME[k])}" width="300" height="300" loading="lazy"></a>' for k in ORDER)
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
    for path, fn in (("podcasts/index.html", podcasts_page), ("affiliates/index.html", affiliates_page)):
        os.makedirs(os.path.join(ROOT, os.path.dirname(path)), exist_ok=True)
        open(os.path.join(ROOT, path), "w", encoding="utf8").write(fn(head, foot))
        print("wrote", path)

/* ============================================================
   Lucid - interactions: pricing calculator, testimonials, nav
   ============================================================ */

/* ---------- Progressive-enhancement flag ---------- */
document.documentElement.classList.add('js');

/* ---------- First-touch capture cookie (added 2026-12-03) ----------
   Every CTA forwards the CURRENT page's query params (see lucidCtaUrl below), but a visitor
   who lands on one page with real attribution (utm_source=chatgpt.com, an fbclid, a Google
   organic referrer) and then clicks around to another page before hitting a CTA loses that
   signal entirely -- the second page's URL has none of it. A 10-day PostHog check (2026-12-03)
   found this matters: 81% of sessions site-wide already carry zero referrer/utm signal, and
   3 real leads (Durunna, Allison, Boulanger) were misattributed partly because nothing
   preserved the original landing page's data past that first pageview.
   Captures utm params and click-ids plus document.referrer ONCE, on the first pageview that
   has any of them, into a cookie scoped to the eTLD+1 (.lucid.now) so it's readable by both
   www and get (NOT a fix for contact.lucid.now/Zellify -- that's a separate app we don't
   control; this only backfills params into OUR OWN CTA links before they leave this site).
   Never overwrites a value already captured -- first touch wins, same semantics as Zellify's
   own first_touch_* fields. */
(function () {
  var CAPTURE_KEYS = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'utm_id',
    'fbclid', 'gclid', 'gclsrc', 'gad_source', 'msclkid', 'ttclid'];
  function readCookie(name) {
    var m = document.cookie.match('(?:^|; )' + name + '=([^;]*)');
    return m ? decodeURIComponent(m[1]) : null;
  }
  function writeCookie(name, value) {
    var oneYear = 60 * 60 * 24 * 365;
    document.cookie = name + '=' + encodeURIComponent(value) + '; Max-Age=' + oneYear +
      '; Path=/; Domain=.lucid.now; SameSite=Lax' + (location.protocol === 'https:' ? '; Secure' : '');
  }
  try {
    if (readCookie('lucid_ft')) return; // first touch already captured, never overwrite
    var qs = new URLSearchParams(location.search);
    var captured = {};
    var hasAny = false;
    CAPTURE_KEYS.forEach(function (k) {
      if (qs.has(k)) { captured[k] = qs.get(k); hasAny = true; }
    });
    if (document.referrer) captured.referrer = document.referrer;
    if (hasAny || document.referrer) {
      captured.landing_url = location.href;
      captured.ts = new Date().toISOString();
      writeCookie('lucid_ft', JSON.stringify(captured));
    }
  } catch (e) { /* cookies disabled or blocked -- fail silent, no attribution is better than a broken page */ }
})();

/* ---------- Shared CTA URL builder: ONE global, dynamic function every CTA on
   every page (incl. header) routes through. Defined first, before anything
   else in this file, since some CTA markup (the pricing calculator's tax
   panel below) is built synchronously at load and calls this immediately -
   it must already exist by then. Default destination is
   https://contact.lucid.now/zc/382 (funnel 3138). Briefly moved to zf/2982
   on 2026-11-30 while chasing a suspected Zellify ingest bug on 3138, then
   reverted same day: 3138's own ingest pipeline checks out fine (allowlisted,
   accepts events, 0 rejections live) - the real still-open gap is real
   FB-in-app-browser ad-click traffic never sending the ingest request at
   all, root cause unconfirmed, Asana 1221036829978075. Override sitewide
   with window.__CTA_BASE__ (set before this script runs) if the destination
   ever needs to change again.
   Always carries every current URL query param (utm_*, fbclid, gclid, hsa_*,
   etc. - whatever the visitor arrived with) plus a cta= label identifying which
   button was clicked. A CTA whose href is already hardcoded to a
   contact.lucid.now URL (optionally with its own ?cta=) keeps that path and its
   own params; only params missing from it get filled in from the current URL
   and from the generated cta id, nothing already present gets overwritten. ---------- */
window.lucidCtaUrl = function (ctaId, baseOverride) {
  var base = baseOverride || (typeof window !== 'undefined' && window.__CTA_BASE__) || 'https://contact.lucid.now/zc/382';
  var qIdx = base.indexOf('?');
  var path = qIdx === -1 ? base : base.slice(0, qIdx);
  var qs = new URLSearchParams(qIdx === -1 ? '' : base.slice(qIdx));
  new URLSearchParams(location.search).forEach(function (v, k) { if (!qs.has(k)) qs.set(k, v); });
  // Fall back to the first-touch cookie for any param still missing (added 2026-12-03) --
  // covers a visitor who landed with real attribution on an earlier page and has since
  // navigated to a page whose own URL carries none of it. Never overwrites a param already
  // present from the base or the current URL.
  try {
    var m = document.cookie.match('(?:^|; )lucid_ft=([^;]*)');
    if (m) {
      var ft = JSON.parse(decodeURIComponent(m[1]));
      Object.keys(ft).forEach(function (k) {
        if (k === 'referrer' || k === 'landing_url' || k === 'ts') return;
        if (!qs.has(k) && ft[k]) qs.set(k, ft[k]);
      });
    }
  } catch (e) { /* malformed/blocked cookie -- ignore, current-URL params still apply */ }
  if (ctaId && !qs.has('cta')) qs.set('cta', ctaId);
  return path + (qs.toString() ? '?' + qs.toString() : '');
};

/* ---------- Mobile nav ---------- */
(function () {
  var toggle = document.getElementById('navToggle');
  var links = document.getElementById('navLinks');
  if (toggle && links) {
    toggle.addEventListener('click', function () {
      var open = links.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
      toggle.textContent = open ? '✕' : '☰';
    });
  }
})();

/* ---------- Transparent nav that solidifies on scroll ----------
   Blends with the hero at the very top, fades to frosted-white once the
   user scrolls, for a seamless premium look instead of a hard header block. */
(function () {
  var nav = document.querySelector('.nav');
  if (!nav) return;
  function onScroll() {
    if (window.scrollY > 24) nav.classList.add('scrolled');
    else nav.classList.remove('scrolled');
  }
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });
})();

/* ---------- Blog index: category filter + search (client-side) ---------- */
(function () {
  var grid = document.getElementById('blogGrid');
  if (!grid) return;
  var cards = Array.prototype.slice.call(grid.querySelectorAll('.blog-card'));
  var tabs = document.getElementById('blogTabs');
  var search = document.getElementById('blogSearch');
  var noResults = document.getElementById('blogNoResults');
  var cat = 'all', q = '';
  function apply() {
    var shown = 0;
    cards.forEach(function (c) {
      var okCat = cat === 'all' || c.getAttribute('data-cat') === cat;
      var okQ = !q || (c.getAttribute('data-title') || '').indexOf(q) !== -1;
      var show = okCat && okQ;
      c.style.display = show ? '' : 'none';
      if (show) shown++;
    });
    if (noResults) noResults.hidden = shown !== 0;
  }
  if (tabs) tabs.addEventListener('click', function (e) {
    var b = e.target.closest('.blog-tab');
    if (!b) return;
    cat = b.getAttribute('data-cat');
    tabs.querySelectorAll('.blog-tab').forEach(function (t) { t.classList.toggle('active', t === b); });
    apply();
  });
  if (search) search.addEventListener('input', function () {
    q = search.value.trim().toLowerCase(); apply();
  });
})();

/* ---------- Reveal on scroll (respects reduced-motion) ---------- */
(function () {
  var els = document.querySelectorAll('.reveal');
  if (!els.length) return;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce || !('IntersectionObserver' in window)) {
    els.forEach(function (el) { el.classList.add('in'); });
    return;
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
    });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
  els.forEach(function (el) { io.observe(el); });
})();

/* ---------- Testimonial carousel (centered feature) ---------- */
(function () {
  var dots = document.getElementById('testiDots');
  if (!dots) return;
  var data = [
    { q: "Sigma Orthopedics is Dr. McCormick's orthopedic practice within a broader portfolio of <b>nine healthcare businesses</b>. With elite training from <b>Harvard University and the University of Pennsylvania</b>, service as a <b>U.S. Navy flight surgeon</b>, and experience treating teams like the <b>Chicago Bulls and New England Patriots</b>.", name: "Dr. Frank McCormick, M.D.", role: "Founder, Sigma", img: "assets/img/avatar-12.webp?v=4" },
    { q: "Runs Nanoom Medical Group, a <b>multi-entity medical organization</b> spanning primary care, cosmetic surgery, and an IPA across <b>California and Maryland</b> - consolidated with Lucid.", name: "Edwin Choi", role: "Nanoom Medical Group", img: "assets/img/nanoom.svg" },
    { q: "The owner of Ascend Behavioral Health Network, a <b>nationwide network of behavioral health facilities</b> focused on delivering accessible, affordable, and high-quality mental health and substance use care across <b>multiple locations</b>. She is also the owner of <b>Archangel Centers</b>, where she leads primary mental health and substance use treatment for adolescents and adults.", name: "Samantha Hewett", role: "Ascend Behavioral Health", img: "assets/img/avatar-45.webp?v=4" },
    { q: "Founder of Modern Thyroid Clinic in Austin, a <b>nationally recognized thyroid specialist, TEDx speaker, and author</b> scaling patient-first endocrine care.", name: "McCall McPherson, PA‑C", role: "Founder, Modern Thyroid Clinic", img: "assets/img/mccall.webp?v=4" },
    { q: "Founder of Skin MD, a <b>fast-growing dermatology and medical-aesthetics practice</b> - with Lucid keeping the finances clean as she scales.", name: "Dr. Tracie Swayden", role: "Founder, Skin MD", img: "assets/img/tracie.webp?v=4" },
    { q: "Terraway is an innovative health and food tech startup led by Erin Fitzgerald. It received a <b>White House Champion of Change Award</b> and was named to <b>Crain's Chicago 40 Under 40</b>. <b>\"Wow, you guys are lightning fast. Sometime you will have to show me behind the scenes what you do and how you do it! CFOs for life for me.\"</b>", name: "Erin Fitzgerald", role: "Business Owner, Terraway", img: "assets/img/fitzgerald.webp?v=4" },
    { q: "Lumino is a next-gen fintech platform that transforms how businesses get paid, build wealth, and give back. Managing <b>over $200M in payments</b>. <b>\"Just want to say props to the whole Lucid team. We pulled up the Lucid platform in a meeting with a VC and they were extremely impressed. His jaw just about dropped when he saw October was even up to date. Thank you!\"</b>", name: "Giorgio Riccio", role: "Founder, Lumino Technologies", img: "assets/img/giorgio.jpg?v=1" },
    { q: "Founder of Restorative Resilience Counseling, a <b>trauma-focused private counseling practice</b> built on steady, people-first care.", name: "Victoria Hudson", role: "Founder, Restorative Resilience Counseling", img: "assets/img/victoria.webp?v=4" },
    { q: "Founder of AmarilloMD, a <b>direct-care medical practice</b>, and a <b>published physician</b> focused on accessible, transparent care.", name: "Dr. Deb Moore, M.D.", role: "Founder, AmarilloMD", img: "assets/img/amarillo.webp?v=4" },
    { q: "Founder of T1D Screening Queen, an <b>early type-1 diabetes screening practice</b> and advocacy effort expanding access across South Florida.", name: "Lauri Deane", role: "Founder, T1D Screening Queen", img: "assets/img/t1d.webp?v=4" },
    { q: "Founder of AR Health Solutions, an independent health practice getting <b>clean, real-time books from day one</b> with Lucid.", name: "Alex Alcantar", role: "Founder, AR Health Solutions", img: "assets/img/arhealth.svg" }
  ];
  var q = document.getElementById('tqQuote');
  var name = document.getElementById('tqName');
  var role = document.getElementById('tqRole');
  var img = document.getElementById('tqImg');
  var i = 0, timer;

  function render(n) {
    i = n;
    var d = data[n];
    q.innerHTML = "<span class=\"tq-text\">" + d.q + "</span>";
    name.textContent = d.name;
    role.textContent = d.role;
    img.src = d.img;
    Array.prototype.forEach.call(dots.children, function (b, idx) {
      b.classList.toggle('active', idx === n);
    });
  }
  function next() { render((i + 1) % data.length); }

  data.forEach(function (_, idx) {
    var b = document.createElement('button');
    b.type = 'button';
    b.setAttribute('aria-label', 'Show testimonial ' + (idx + 1));
    b.addEventListener('click', function () { render(idx); reset(); });
    dots.appendChild(b);
  });
  function reset() { clearInterval(timer); timer = setInterval(next, 6000); }
  data.forEach(function(d){var im=new Image();im.decoding="async";im.src=d.img;});
  render(0); reset();
})();

/* ---------- Pricing calculator ---------- */
(function () {
  var mount = document.getElementById('calcMount') || document.getElementById('calcMountFull');
  if (!mount) return;

  var fmt = function (n) { return '$' + Math.round(n).toLocaleString('en-US'); };

  // Animate a number from 0 up to target (used on the price + tax-credits figures)
  function countUp(el, target, prefix, suffix) {
    prefix = prefix || ''; suffix = suffix || '';
    var dur = 650, t0 = null, from = 0;
    function step(ts) {
      if (!t0) t0 = ts;
      var p = Math.min((ts - t0) / dur, 1), e = 1 - Math.pow(1 - p, 3);
      el.textContent = prefix + Math.round(from + (target - from) * e).toLocaleString('en-US') + suffix;
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  // Pricing source of truth: Lucid's live Stripe catalog (bookkeeping_t1-t5 / cfo_t1-t5,
  // identical on both products) + the business-owner-confirmed first-12-months promo
  // ladder (lucid-stripe-billing tiers.py MONTHLY_DISCOUNT_TIER_TABLE / ANNUAL_DISCOUNT_
  // TIER_TABLE). Verified against live Stripe Price objects 2026-12-28 - do not derive
  // these numbers from each other with a formula again, copy them from Stripe if they
  // ever change. mFull/yFull = month-13+ price (yFull is the per-month-equivalent of the
  // real annual Price, i.e. that Price's unit_amount / 12). mPromo/yPromo = what a client
  // actually pays for their first 12 months (never its own Stripe Price - sized as a coupon).
  var TIER_TABLE = [
    { upTo: 20000,  mPromo: 150, mFull: 300,  yPromo: 130, yFull: 260 },
    { upTo: 50000,  mPromo: 260, mFull: 500,  yPromo: 220, yFull: 430 },
    { upTo: 100000, mPromo: 350, mFull: 650,  yPromo: 300, yFull: 550 },
    { upTo: 150000, mPromo: 450, mFull: 850,  yPromo: 380, yFull: 720 },
    { upTo: 200000, mPromo: 550, mFull: 1000, yPromo: 470, yFull: 850 }
  ];
  // Matches lucid-stripe-billing's resolve_tier() exactly: a band's "upTo" is an
  // EXCLUSIVE upper bound, so a value sitting exactly on a boundary (e.g. $50,000)
  // already belongs to the NEXT (higher) tier, not the one below it. Tested there as
  // test_boundary_dollars_land_on_the_higher_band - keep this a strict "<", never "<=".
  function tierFor(v) {
    for (var i = 0; i < TIER_TABLE.length; i++) {
      if (v < TIER_TABLE[i].upTo) return TIER_TABLE[i];
    }
    return TIER_TABLE[TIER_TABLE.length - 1];
  }

  // Per-tab configuration. tier() returns the matching TIER_TABLE row.
  var TABS = [
    {
      id: 'bookkeeping', label: 'Bookkeeping',
      best: 'For practices that want accurate monthly books, closed and reviewed by a dedicated expert.',
      staff: ['Dedicated Accountant (CPA)', 'Dedicated Account Manager'],
      platforms: ['Bookkeeping Platform', 'Reconciliation Platform'],
      other: ['24/7 Slack Support', 'Monthly financial reporting package', 'Month-to-month - no annual lock-in'],
      sliderLabel: 'Monthly spending', min: 0, max: 200000, step: 1000, value: 20000,
      tier: tierFor
    },
    { id: 'taxes', label: 'Taxes', taxCards: true },
    {
      id: 'cfo', label: 'CFO Services',
      best: 'For practices seeking to analyze performance, forecast, and discover key insights.',
      staff: ['Dedicated CFO', 'Dedicated Account Manager'],
      platforms: ['Full Access to the Lucid Cashflow Reporting &amp; Forecasting Platform'],
      other: ['24/7 Slack Support', 'Custom financial model with strategic insights', 'Budget vs. actuals variance analysis', 'Scenario planning model', 'Industry-specific KPI dashboard'],
      sliderLabel: 'Your Monthly Expenses', min: 0, max: 200000, step: 1000, value: 20000,
      tier: tierFor
    },
    { id: 'credits', label: 'Tax Credits', credits: true }
  ];

  // Build DOM
  var calc = document.createElement('div');
  calc.className = 'calc';

  var tabsEl = document.createElement('div');
  tabsEl.className = 'calc-tabs';
  TABS.forEach(function (t, idx) {
    var b = document.createElement('button');
    b.className = 'calc-tab' + (idx === 0 ? ' active' : '');
    b.textContent = t.label;
    b.dataset.tab = t.id;
    tabsEl.appendChild(b);
  });

  var body = document.createElement('div');
  body.className = 'calc-body';

  TABS.forEach(function (t, idx) {
    var panel = document.createElement('div');
    panel.className = 'calc-panel' + (idx === 0 ? ' active' : '');
    panel.dataset.panel = t.id;

    if (t.credits) {
      panel.innerHTML =
        '<div class="credits">' +
          '<div class="found"><small>Total credits found for practices</small><span class="found-row"><span class="found-check" aria-hidden="true">✓</span><span data-found>$50,711</span></span></div>' +
          '<p class="pledge">We only get paid if you do.</p>' +
          '<p>Our experts surface every credit your practice qualifies for and handle all the paperwork. ' +
          'If no credits can be claimed, you pay <strong>$0</strong>.</p>' +
          '<a href="pricing.html" class="btn btn-primary btn-lg" style="margin-top:8px;">Get started</a>' +
        '</div>';
      body.appendChild(panel);
      return;
    }

    // Taxes: two-card layout (Tax Essentials + Additional Services) - mirrors www.lucid.now
    if (t.taxCards) {
      panel.innerHTML =
        '<div class="plans tax-plans">' +
          '<div class="plan">' +
            '<h3>Tax Essentials</h3>' +
            '<p class="desc">For all types of entities, from LLCs to C-Corporations.</p>' +
            '<ul class="tax-essentials">' +
              '<li>Dedicated Tax Accountant</li>' +
              '<li>Dedicated Account Manager</li>' +
            '</ul>' +
            '<div class="price"><span class="plan-was">$200/mo</span> $150<small>/mo</small></div>' +
            '<a href="' + window.lucidCtaUrl('TalkToExpert') + '" rel="noopener" class="btn btn-primary">Talk to Experts</a>' +
          '</div>' +
          '<div class="plan featured">' +
            '<span class="pop">Most popular</span>' +
            '<h3>Additional Services</h3>' +
            '<p class="desc">Add-on filings that are otherwise not available in the Essentials package.</p>' +
            '<ul class="addon-list">' +
              '<li><span class="addon-name">Foreign Bank Account - FBAR</span><b class="addon-price"><span class="ck-mini" aria-hidden="true">✓</span> $42/bank</b></li>' +
              '<li><span class="addon-name">Foreign Shareholders - 5472</span><b class="addon-price"><span class="ck-mini" aria-hidden="true">✓</span> $42/shareholder</b></li>' +
              '<li><span class="addon-name">Additional State Filings</span><b class="addon-price"><span class="ck-mini" aria-hidden="true">✓</span> $25/state</b></li>' +
              '<li><span class="addon-name">Foreign Subsidiaries - 5471</span><b class="addon-price"><span class="ck-mini" aria-hidden="true">✓</span> $125/subsidiary</b></li>' +
            '</ul>' +
            '<a href="' + window.lucidCtaUrl('GetStarted') + '" rel="noopener" class="btn btn-primary">Get Started</a>' +
          '</div>' +
        '</div>' +
        '<p class="tax-foot">*Displayed figures are the yearly cost apportioned over 12 months.</p>';
      body.appendChild(panel);
      return;
    }

    panel.innerHTML =
      '<p class="calc-best">' + t.best + '</p>' +
      '<ul class="calc-incl">' +
        (t.staff || []).map(function (f) { return '<li class="incl-staff"><span class="ck" aria-hidden="true">✓</span>' + f + '</li>'; }).join('') +
        (t.platforms || []).map(function (f) { return '<li class="incl-platform"><span class="ck" aria-hidden="true">✓</span>' + f + '</li>'; }).join('') +
        (t.other || []).map(function (f) { return '<li class="incl-other"><span class="ck" aria-hidden="true">✓</span>' + f + '</li>'; }).join('') +
      '</ul>' +
      '<div class="toggle-row">' +
        '<div class="seg" data-cycle>' +
          '<button data-cycle-val="monthly">Monthly</button>' +
          '<button class="active" data-cycle-val="yearly">Yearly</button>' +
        '</div>' +
        '<span class="save-pill">💡 2 months free</span>' +
      '</div>' +
      '<div class="calc-split">' +
        '<div>' +
          '<div class="slider-label"><span>' + t.sliderLabel + '</span><b data-amount></b></div>' +
          '<input type="range" min="' + t.min + '" max="' + t.max + '" step="' + t.step + '" value="' + t.value + '" data-slider aria-label="' + t.sliderLabel + '" />' +
          '<div class="range-ends"><span>' + fmt(t.min) + '</span><span>' + fmt(t.max) + '+</span></div>' +
        '</div>' +
        '<div class="calc-out">' +
          '<span class="limited">✨ Limited Time Offer</span>' +
          '<div class="was" data-was></div>' +
          '<div class="price"><span data-price></span><small>/mo</small></div>' +
          '<div class="saving" data-saving></div>' +
          '<a href="pricing.html" class="btn btn-primary">Get Started</a>' +
        '</div>' +
      '</div>';
    body.appendChild(panel);

    // wire up this panel
    var slider = panel.querySelector('[data-slider]');
    var amount = panel.querySelector('[data-amount]');
    var priceEl = panel.querySelector('[data-price]');
    var wasEl = panel.querySelector('[data-was]');
    var savingEl = panel.querySelector('[data-saving]');
    var smallEl = panel.querySelector('.price small');
    var ctaEl = panel.querySelector('.calc-out .btn');
    var outEl = panel.querySelector('.calc-out');
    var cycleBtns = panel.querySelectorAll('[data-cycle] button');
    var cycle = 'yearly';

    function update(animate) {
      var v = +slider.value;
      slider.style.setProperty('--fill', Math.round((v - t.min) / (t.max - t.min) * 100) + '%');
      amount.textContent = fmt(v) + (v >= t.max ? '+' : '');
      if (outEl) { outEl.classList.remove('flash'); void outEl.offsetWidth; outEl.classList.add('flash'); }
      // At the top of the range (>$200k etc.), show a custom quote instead of a price
      if (v >= t.max) {
        priceEl.textContent = 'Custom';
        if (smallEl) smallEl.textContent = ' quote';
        wasEl.textContent = '';
        savingEl.textContent = 'Tailored to your practice - let’s talk';
        if (ctaEl) ctaEl.textContent = 'Get a quote';
        return;
      }
      if (smallEl) smallEl.textContent = '/mo';
      if (ctaEl) ctaEl.textContent = 'Get Started';
      // Real Stripe tier numbers (see TIER_TABLE above) - no derived/approximated math.
      var row = t.tier(v);
      if (cycle === 'yearly') {
        var yNow = row.yPromo, yWas = row.yFull;
        if (animate) countUp(priceEl, yNow, '$'); else priceEl.textContent = fmt(yNow);
        wasEl.textContent = fmt(yWas) + '/mo';
        savingEl.textContent = 'You are saving ' + fmt((yWas - yNow) * 12) + '/yr';
      } else {
        var mNow = row.mPromo, mWas = row.mFull;
        if (animate) countUp(priceEl, mNow, '$'); else priceEl.textContent = fmt(mNow);
        wasEl.textContent = fmt(mWas) + '/mo';
        savingEl.textContent = 'You are saving ' + fmt((mWas - mNow) * 12) + '/yr';
      }
    }
    slider.addEventListener('input', function () { update(false); });
    cycleBtns.forEach(function (b) {
      b.addEventListener('click', function () {
        cycleBtns.forEach(function (x) { x.classList.remove('active'); });
        b.classList.add('active');
        cycle = b.dataset.cycleVal;
        update(true);
      });
    });
    panel._update = update;
    update(false); // instant on first render; count-up fires on tab/cycle/slider changes
  });

  calc.appendChild(tabsEl);
  calc.appendChild(body);
  mount.appendChild(calc);

  // tab switching
  tabsEl.addEventListener('click', function (e) {
    var btn = e.target.closest('.calc-tab');
    if (!btn) return;
    tabsEl.querySelectorAll('.calc-tab').forEach(function (b) { b.classList.remove('active'); });
    btn.classList.add('active');
    body.querySelectorAll('.calc-panel').forEach(function (p) {
      var on = p.dataset.panel === btn.dataset.tab;
      p.classList.toggle('active', on);
      if (on) {
        if (p._update) p._update(true);
        var f = p.querySelector('[data-found]');
        if (f) countUp(f, 50711, '$');
      }
    });
  });
})();

/* ---------- Lite YouTube facade (no iframe until clicked) ---------- */
(function () {
  var nodes = document.querySelectorAll('.yt-lite');
  Array.prototype.forEach.call(nodes, function (el) {
    el.setAttribute('role', 'button');
    el.setAttribute('tabindex', '0');
    function load() {
      var id = el.getAttribute('data-id');
      var ifr = document.createElement('iframe');
      ifr.setAttribute('allow', 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture');
      ifr.setAttribute('allowfullscreen', '');
      ifr.setAttribute('title', 'Lucid platform video');
      ifr.src = 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&rel=0';
      el.innerHTML = '';
      el.appendChild(ifr);
      el.classList.add('loaded');
    }
    el.addEventListener('click', load);
    el.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); load(); }
    });
  });
})();

/* ---------- Rotating hero word (Business / Medical Practice / Medical Group) ---------- */
(function () {
  var el = document.getElementById('rotWord');
  if (!el) return;
  var words = ['Business', 'Private Practice', 'Medical Group'];
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce) return;
  var i = 0;
  setInterval(function () {
    el.classList.add('swap');
    setTimeout(function () {
      i = (i + 1) % words.length;
      el.textContent = words[i];
      el.classList.remove('swap');
    }, 300);
  }, 2200);
})();

/* ---------- Shared event logger: pushes to GTM dataLayer (GA4 picks it up
   via a Custom Event trigger) and to PostHog, so every tracked action is
   logged identically to both. ---------- */
function lucidTrackEvent(name, data) {
  window.dataLayer = window.dataLayer || [];
  window.dataLayer.push(Object.assign({ event: name }, data));
  if (window.posthog && window.posthog.capture) window.posthog.capture(name, data);
}

/* ---------- CTA tracking: wires every CTA through window.lucidCtaUrl above
   with a section+action identifier (e.g. cta=GetStarted) for the cta_id used
   in the cta_click event, and logs that event to GTM/PostHog on every click. ---------- */
(function () {
  function cap(s) { return s ? s.charAt(0).toUpperCase() + s.slice(1) : ''; }
  // "specialty-ophthalmology" / "Primary Care" -> "SpecialtyOphthalmology" / "PrimaryCare"
  function pascal(s) { return (s || '').split(/[^A-Za-z0-9]+/).map(cap).join(''); }
  function action(txt) {
    var t = txt.trim().toLowerCase();
    if (t.indexOf('book a call') > -1) return 'BookACall';
    if (t.indexOf('get a quote') > -1) return 'GetQuote';
    if (t.indexOf('get my free estimate') > -1) return 'GetEstimate';
    if (t.indexOf('get started') > -1) return 'GetStarted';
    if (t.indexOf('talk to an expert') > -1 || t.indexOf('talk to experts') > -1) return 'TalkToExpert';
    if (t === 'log in' || t.indexOf('log in') > -1) return 'Login';
    return null;
  }
  var page = ((location.pathname.split('/').pop() || 'index').replace('.html', '')) || 'index';

  // Rewrites href + computes tracking data for one <a>. Called at page load for
  // everything already in the DOM, and lazily (via delegation below) for anything
  // added/rebuilt afterward - e.g. the Specialties-tab panel and pricing calculator
  // tabs rewrite their own innerHTML after this script runs, so a one-time
  // querySelectorAll alone would permanently miss those buttons.
  function wire(a) {
    if (a.__ctaWired) return a.__ctaData;
    var act = action(a.textContent); if (!act) { a.__ctaWired = true; return null; }
    // sec must be unique per visible button location on a page, so the same
    // button text in two places (e.g. header vs hero "Get Started") stays
    // distinguishable in PostHog/GA4 via cta_section + cta_id.
    var sec;
    if (a.closest('.nav-dd')) sec = 'HeaderSpecialtiesMenu'; // dropdown footer link (also the only CTA inside the mobile hamburger menu)
    else if (a.closest('header.nav')) sec = 'Header';
    else if (a.classList.contains('sticky-cta')) sec = 'StickyMobile';
    else if (a.closest('.calc')) { var p = a.closest('.calc-panel'); sec = 'PricingTab' + cap(p && p.dataset.panel); }
    else if (a.closest('#specPanel')) { var t = document.querySelector('#specTabs .active'); sec = 'SpecialtiesTab' + pascal(t ? t.textContent : ''); }
    else if (a.closest('.hero, .spec-hero')) sec = 'FirstSection';
    else if (a.closest('.cta-band, .spec-cta')) sec = 'Bottom';
    else if (a.closest('#how')) {
      var fc = a.closest('.feature-copy'), all = document.querySelectorAll('#how .feature-copy');
      var n = fc ? Array.prototype.indexOf.call(all, fc) + 1 : 0;
      sec = 'HowItWorks' + (n > 0 ? n : '');
    }
    else { var s = a.closest('section'); sec = pascal((s && (s.id || s.classList[0])) || 'Page'); }
    var generatedCta = pascal(page) + sec + act;
    var existingHref = a.getAttribute('href') || '';
    // Every CTA routes through the one shared window.lucidCtaUrl() builder above.
    // A CTA whose href is already hardcoded to a contact.lucid.now URL keeps that
    // path + its own params (lucidCtaUrl only fills in what's missing); everything
    // else gets the sitewide default (window.__CTA_BASE__, normally
    // https://contact.lucid.now/zc/382). URL cta= param stays the short ACTION id
    // (GetStarted/TalkToExpert/etc, same scheme as before) - the richer per-button
    // id (Page+Section+Action) is only on the cta_click EVENT below (cta_id), so
    // analytics still knows exactly which button was clicked.
    var isExternal = existingHref.indexOf('https://contact.lucid.now/') === 0;
    var href = window.lucidCtaUrl(act, isExternal ? existingHref : undefined);
    var cta = generatedCta;
    a.setAttribute('href', href);
    a.setAttribute('rel', 'noopener');
    a.__ctaWired = true;
    a.__ctaData = { text: a.textContent.trim(), sec: sec, act: act, cta: cta, href: href };
    return a.__ctaData;
  }

  document.querySelectorAll('a.btn, .nav-links a').forEach(wire);

  // Capturing-phase delegation: fires before the browser's own navigation, so
  // wiring a never-before-seen button here (first click on dynamically added
  // content) still rewrites its href in time for the click to follow it.
  // Read by LUCID-CLICK-TRACKER synchronously on click: richer CTA params for the 3-platform cta_click event.
  window.__lucidCtaExtraFor = function (el) {
    var a = el && el.closest ? el.closest('a.btn, .nav-links a') : null;
    if (!a) return null;
    var d = wire(a); if (!d) return null;
    return { cta_text: d.text, cta_section: d.sec, cta_action: d.act, cta_id: d.cta, cta_destination: d.href };
  };

  document.addEventListener('click', function (e) {
    var a = e.target.closest('a.btn, .nav-links a');
    if (!a) return;
    var data = wire(a);
    if (!data) return;
    var ctaData = {
      cta_text: data.text,
      cta_section: data.sec,
      cta_action: data.act,
      cta_id: data.cta,
      cta_destination: data.href
    };
    if (window.__lucidClickTracker) {
      // LUCID-CLICK-TRACKER (head) already sent cta_click to PostHog + GA4 + Meta (CTAClick) using window.__lucidCtaExtraFor below.
      window.dataLayer = window.dataLayer || [];
      window.dataLayer.push(Object.assign({ event: 'cta_click' }, ctaData));
    } else {
      lucidTrackEvent('cta_click', ctaData);
    }
  }, true);
})();

/* ---------- Section-scroll tracking: tag the URL with ?section=<id> and log
   a section_scroll event whenever an in-page anchor link jumps to a section,
   so attribution/replay can see which on-page CTA path a visitor took. ---------- */
(function () {
  document.querySelectorAll('a[href^="#"]').forEach(function (a) {
    var id = a.getAttribute('href').slice(1);
    if (!id) return;
    a.addEventListener('click', function () {
      if (history && history.replaceState) {
        history.replaceState(null, '', location.pathname + '?section=' + id + '#' + id);
      }
      lucidTrackEvent('section_scroll', { section: id });
    });
  });
})();

/* ---------- Industries nav dropdown toggle ---------- */
(function(){
  var btns=document.querySelectorAll('.nav-dd-btn');
  if(!btns.length) return;
  btns.forEach(function(btn){
    btn.addEventListener('click',function(){
      var dd=btn.parentNode, open=dd.classList.toggle('open');
      btn.setAttribute('aria-expanded', open?'true':'false');
    });
  });
  document.addEventListener('click',function(e){
    document.querySelectorAll('.nav-dd.open').forEach(function(dd){
      if(!dd.contains(e.target)){ dd.classList.remove('open'); var b=dd.querySelector('.nav-dd-btn'); if(b) b.setAttribute('aria-expanded','false'); }
    });
  });
})();

/* ---------- Specialties we serve (tabbed landing section) ---------- */
(function(){
  var tabsEl=document.getElementById('specTabs'), panelEl=document.getElementById('specPanel');
  if(!tabsEl||!panelEl) return;
  var SPEC=[{"short": "Primary Care", "name": "Primary Care / Family Medicine", "icon": "🩺", "desc": "From capitation to fee-for-service, we keep your books clean across every payer - so you can focus on panels, not paperwork.", "href": "/specialty/primary-care/"}, {"short": "Orthopedics", "name": "Orthopedics / Sports Medicine", "icon": "🦴", "desc": "Surgical revenue, ASC splits, and implant costs - tracked precisely, with real-time margins across every procedure.", "href": "/specialty/orthopedics/"}, {"short": "Dermatology", "name": "Dermatology", "icon": "🧴", "desc": "Cosmetic vs. medical mix, product inventory, and injectables - categorized automatically, with clear profit by service line.", "href": "/specialty/dermatology/"}, {"short": "Medical Group", "name": "Medical Group / Several Locations", "icon": "🏥", "desc": "Multi-location, multi-entity, PC-MSO structures - consolidated dashboards and intercompany reconciliation in one place.", "href": "/specialty/medical-group/"}, {"short": "Ophthalmology", "name": "Ophthalmology / Eye Care", "icon": "👁️", "desc": "Optical retail, surgical, and exam revenue - separated cleanly, so you see the margin on every side of the practice.", "href": "/specialty/ophthalmology/"}, {"short": "Medical Spa", "name": "Medical Spa / Aesthetics", "icon": "💆", "desc": "Memberships, packages, retail, and injectables - deferred revenue and product costs handled right, automatically.", "href": "/specialty/medical-spa/"}, {"short": "Behavioral Health", "name": "Mental / Behavioral Health", "icon": "🧠", "desc": "Multi-clinician groups and insurance + private-pay mix - clean books and real-time clarity across every provider.", "href": "/specialty/behavioral-health/"}, {"short": "Physical Therapy", "name": "Physical Therapy", "icon": "🏃", "desc": "Visit-based revenue, authorizations, and multi-site PT - tracked in real time with clear per-location performance.", "href": "/specialty/physical-therapy/"}, {"short": "Nutrition", "name": "Nutrition / Dietitian", "icon": "🥗", "desc": "Private-pay packages, superbills, and telehealth - simple, accurate books built for a lean practice.", "href": "/specialty/nutrition-dietitian/"}, {"short": "Speech Therapy", "name": "Speech / Language Therapy", "icon": "🗣️", "desc": "Session-based billing, school contracts, and teletherapy - organized books so you can focus on clients.", "href": "/specialty/speech-therapy/"}, {"short": "Dental", "name": "Dentistry / Oral Health", "icon": "🦷", "desc": "From insurance claims to patient payment plans, we keep your books clean across every chair - so you can focus on smiles, not spreadsheets.", "href": "/specialty/dental/"}, {"short": "Psychology", "name": "Psychology", "icon": "🧩", "desc": "Testing paid in hours before it is paid in cash, plus psychometrist and postdoc payroll - tracked so testing and therapy margins are both clear.", "href": "/specialty/psychology/"}, {"short": "Psychiatry", "name": "Psychiatry", "icon": "💊", "desc": "TMS and Spravato cash timing, short visits that hide admin load - tracked so device decisions and payer mix both pencil out.", "href": "/specialty/psychiatry/"}, {"short": "ABA Therapy", "name": "ABA Therapy", "icon": "🧸", "desc": "Paid hours versus billed hours, state rate cuts, payer concentration - tracked so payroll keeps pace with what actually gets billed.", "href": "/specialty/aba-therapy/"}, {"short": "Plastic Surgery", "name": "Plastic Surgery", "icon": "💎", "desc": "Prepaid surgery deposits and devices that leave a profitable practice cash poor - recognized on the right timeline so cash and profit match.", "href": "/specialty/plastic-surgery/"}, {"short": "Pediatrics", "name": "Pediatrics", "icon": "🍼", "desc": "Vaccine cash-out-first inventory and seasonal highs and lows - tracked so a full schedule turns into real, visible margin.", "href": "/specialty/pediatrics/"}, {"short": "Nurse Practitioner", "name": "Nurse Practitioner", "icon": "🩹", "desc": "Lower per-visit pay, collaboration fees, and a new hire before they can bill - tracked from day one so new owners see real numbers.", "href": "/specialty/nurse-practitioner/"}, {"short": "Telehealth", "name": "Telehealth", "icon": "📱", "desc": "Multi-state licensing and tax filing stacking up per clinician - tracked so compliance cost never hides the real margin.", "href": "/specialty/telehealth/"}, {"short": "More", "name": "Many More Specialties", "icon": "➕", "desc": "Don't see your specialty? We support many more - concierge medicine, surgical groups, dental, veterinary, and beyond. If you run a practice, we can run your books.", "href": "pricing.html", "cta": "Talk to an expert about your practice"}];
  SPEC.forEach(function(s,i){
    var b=document.createElement('button');
    b.type='button'; b.textContent=s.short; b.setAttribute('role','tab');
    if(i===0) b.className='active';
    b.addEventListener('click',function(){ show(i); });
    tabsEl.appendChild(b);
  });
  function show(i){
    for(var j=0;j<tabsEl.children.length;j++){ tabsEl.children[j].classList.toggle('active', j===i); }
    var s=SPEC[i];
    panelEl.innerHTML='<h3><span class="spi" aria-hidden="true">'+s.icon+'</span>'+s.name+'</h3>'+
      '<p>'+s.desc+'</p>'+
      '<a class="btn btn-primary" href="pricing.html">Talk to an Expert</a>';
  }
  show(0);
})();

/* ---------- Mobile sticky CTA: reveal only after the hero buttons scroll away ---------- */
(function(){
  var cta = document.querySelector('.sticky-cta');
  var anchor = document.querySelector('.hero-actions');
  if(!cta || !anchor || !('IntersectionObserver' in window)) return;
  var io = new IntersectionObserver(function(entries){
    cta.classList.toggle('show', !entries[0].isIntersecting);
  }, {threshold:0});
  io.observe(anchor);
})();

/* ---------- The Lucid Experience tabs (video per tab, was gif per tab) ---------- */
(function () {
  var tabs = document.querySelectorAll('.lx-tab');
  var vid = document.getElementById('lxImg');
  var src = document.getElementById('lxSrc');
  var cap = document.getElementById('lxCap');
  var loadingEl = document.getElementById('lxLoading');
  if (!tabs.length || !vid || !src) return;
  var B = 'assets/img/';
  /* Only show "Loading..." if the video hasn't painted a frame ~150ms after
     a source change - avoids a flash when it's already cached (prefetch) or
     loads fast, shows up when it genuinely hasn't loaded yet. */
  var loadingTimer = null;
  function showLoadingSoon() {
    if (!loadingEl) return;
    clearTimeout(loadingTimer);
    loadingTimer = setTimeout(function () { loadingEl.classList.add('show'); }, 150);
  }
  function hideLoading() {
    if (!loadingEl) return;
    clearTimeout(loadingTimer);
    loadingEl.classList.remove('show');
  }
  if (loadingEl) {
    showLoadingSoon();
    vid.addEventListener('loadeddata', hideLoading);
    vid.addEventListener('canplay', hideLoading);
    vid.addEventListener('playing', hideLoading);
  }
  var DATA = [
    { src: 'lx-aiplans.mp4', alt: 'AI-generated financial plan', cap: 'Generate a full financial plan in seconds.' },
    { src: 'lx-aifinancials.mp4', alt: 'AI financials dashboard', cap: 'Live dashboards for every number that matters.' },
    { src: 'lx-budget-vs-actuals.mp4', alt: 'Budget vs actuals comparison', cap: 'See plan vs reality, month over month.' },
    { src: 'lx-whatif-scenarios.mp4', alt: 'What-if scenario planning', cap: 'Model new hires, expansion, and new locations.' },
    { src: 'lx-template-library.mp4', alt: 'Template library', cap: 'Board decks and investor updates, ready to go.' },
    { src: 'lx-ai-conversation.mp4', alt: 'AI conversation copilot', cap: 'Ask your finances anything - get an instant answer.' }
  ];
  tabs.forEach(function (t) {
    t.addEventListener('click', function () {
      var d = DATA[+t.dataset.lx]; if (!d) return;
      tabs.forEach(function (x) { x.classList.remove('active'); x.setAttribute('aria-selected', 'false'); });
      t.classList.add('active'); t.setAttribute('aria-selected', 'true');
      delete src.dataset.src;
      showLoadingSoon();
      src.src = B + d.src; vid.setAttribute('aria-label', d.alt); if (cap) cap.textContent = d.cap;
      vid.load(); vid.play().catch(function () {});
    });
  });
  /* Once the first (lazy-loaded) video is actually playing, warm the browser
     cache for the other 5 in the background (idle, low priority) so a tab
     click later swaps from cache instead of a cold network fetch. */
  var prefetched = false;
  function prefetchRest() {
    if (prefetched) return; prefetched = true;
    var idle = window.requestIdleCallback || function (fn) { setTimeout(fn, 1500); };
    idle(function () {
      DATA.forEach(function (d) {
        var link = document.createElement('link');
        link.rel = 'prefetch'; link.as = 'video'; link.href = B + d.src;
        document.head.appendChild(link);
      });
    });
  }
  vid.addEventListener('playing', prefetchRest, { once: true });
  vid.addEventListener('loadeddata', prefetchRest, { once: true });
})();

/* ---------- Lazy-load autoplay videos on scroll-into-view ---------- */
(function () {
  var vids = document.querySelectorAll('video.lazy-video');
  if (!vids.length) return;
  function startVideo(v) {
    var src = v.querySelectorAll('source');
    src.forEach(function (s) { if (s.dataset.src) { s.src = s.dataset.src; delete s.dataset.src; } });
    v.load();
    v.play().catch(function () {});
  }
  if (!('IntersectionObserver' in window)) {
    vids.forEach(startVideo);
    return;
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { startVideo(e.target); io.unobserve(e.target); }
    });
  }, { rootMargin: '0px 0px 200px 0px', threshold: 0.01 });
  vids.forEach(function (v) { io.observe(v); });
})();

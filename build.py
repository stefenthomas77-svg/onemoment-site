"""Builds the website: python3 build.py   (no packages needed)

Edit data/ for services, plans, fees and industry pages, and src/ for page text. The .html files in the
root are the output that GitHub Pages serves, so never edit those by hand.

python3 build.py dist   writes only the files a visitor needs into dist/, for a host connected to a private repository.
SITE_URL=https://…/     sets the public address used in links and previews.
"""
import html, json, os, pathlib, re, shutil, sys
from urllib.parse import quote

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / sys.argv[1] if len(sys.argv) > 1 else ROOT
SITE = os.environ.get("SITE_URL", "https://stefenthomas77-svg.github.io/onemoment-site/").rstrip("/") + "/"
GUARANTEE = False  # True shows the 10x Cash Guarantee on the home and terms pages
OVERVIEW_TIME = "within 1 hour"  # when the industry overview arrives. Keep the same as OVERVIEW_PROMISE in the form script
REPORT_TIME = "within 2 working days"  # when the detailed report arrives. Keep the same as REPORT_PROMISE in the form script
PRIVACY_LINE = "One Moment Consultancy respects the privacy of its clients. Your information is held in strict confidence, used only to prepare your reports and to correspond with you, and is not shared with any other party."
RBI_RATE = 9.09  # average rate on outstanding bank loans, Reserve Bank of India, November 2026
INDUSTRY_LIST = ["Paints and hardware", "FMCG distribution", "Building materials", "Steel and metal trading", "Electrical goods", "Medical shop or pharma", "Textiles and garments", "Auto parts", "Mobile and electronics shop",
                 "Food processing", "Packaging", "Engineering and fabrication", "Clinic or diagnostic centre", "Furniture and interiors"]  # a name here must also be among the "aliases" of that industry in the Library
GROUPS = json.loads((ROOT / "data/services.json").read_text(encoding="utf-8"))
BENCH = json.loads((ROOT / "data/benchmarks.json").read_text(encoding="utf-8"))
PLANS = json.loads((ROOT / "data/plans.json").read_text(encoding="utf-8"))
INDUSTRIES = json.loads((ROOT / "data/industries.json").read_text(encoding="utf-8"))
ALL = {s["id"]: s for g in GROUPS for s in g["services"]}
esc = html.escape
js = lambda x: json.dumps(x, ensure_ascii=False).replace("</", "<\\/")

PAGES = {  # file: (title, description)
    "index": ("One Moment Consultancy: finance automation for owner-run businesses", "Get paid faster, know your real profit and see your numbers every morning. Finance automation on top of your Tally data, for distributors, retailers and dealers in India."),
    "snapshot": ("Free industry report for your business", "Two free reports for Indian businesses: an overview of your industry, then a detailed review with your own figures beside it."),
    "services": ("Services and prices", "Finance automation, cash control, profit control and dashboards for businesses with ₹5 Cr or more in turnover. See what each service fixes and what it costs."),
    "plans": ("Build your plan", "Pick your turnover, tick the finance services you want and see the monthly fee, the set-up fee and when you pay. Plans from ₹25,000 a month, excluding GST."),
    "calculator": ("Cash Leak Calculator", "Work out how much cash is stuck with your customers and what it costs you in interest. Three numbers, 30 seconds, free."),
    "start": ("Where to start", "Four questions to find the finance service likely to pay off first for your business."),
    "book": ("Book your free cash scan", "A free 45-minute online scan of your own numbers. Read-only, NDA signed first."),
    "terms": ("Engagement terms", "How One Moment Consultancy works with clients: scope, fees and notice."),
    "privacy": ("Privacy notice", "What One Moment Consultancy collects, why, and your rights."),
    "404": ("Page not found", "This page has moved or never existed."),
}
PAGES.update({f"for-{i['id']}": (i["title"], i["desc"]) for i in INDUSTRIES})


def rs(n):
    """150000 -> ₹1,50,000"""
    s = str(n)
    head, tail = s[:-3], s[-3:]
    return "₹" + (re.sub(r"(?<=\d)(?=(\d\d)+$)", ",", head) + "," if head else "") + tail


def fee(s):
    """The fee as one line, used on every page"""
    parts = [f"{rs(s['monthly'])} a month"] if s["monthly"] else []
    parts.insert(1 if s["kind"] != "project" else 0, rs(s["oneTime"]) + (" one-time" if s["monthly"] or s["kind"] != "monthly" else ""))
    return " + ".join(parts)


def lower(t):
    return esc(t[0].lower() + t[1:])


def plan_with(sid):
    return next((p for p in PLANS if sid in p["includes"]), None)


def bands():
    """What the calculator and quiz need to match a plan to a turnover"""
    return [{k: p[k] for k in ("id", "name", "from", "to", "turnover", "gets", "includes")} | {"all": [i for q in PLANS[:PLANS.index(p) + 1] for i in q["includes"]], "m": p["monthly"], "o": p["oneTime"], "fee": fee({**p, "kind": "monthly"})} for p in PLANS]


def shell(name, body):
    title, desc = PAGES[name]
    full = title if "One Moment" in title else f"{title} | One Moment Consultancy"
    url = SITE + ("" if name == "index" else f"{name}.html")
    lost = f'<base href="{SITE}">\n<meta name="robots" content="noindex">\n' if name == "404" else ""  # served at any address, so links need a base
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<!-- Built by build.py. Edit src/ or data/, not this file. -->
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{lost}<title>{esc(full)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="One Moment Consultancy">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}share.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="assets/touch-icon.png">
<link rel="preload" href="assets/fonts/fraunces.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/plex-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/site.css">
</head>
<body>

<header class="top"><div class="wrap">
  <a class="mark" href="./">One Moment<small>Consultancy</small></a>
  <nav aria-label="Main">
    <a class="link" href="./#how">How it works</a>
    <a class="link" href="services.html">Services</a>
    <a class="link" href="plans.html">Build your plan</a>
    <a class="link" href="book.html?src=site-nav">Free cash scan</a>
    <a class="cta" href="snapshot.html#request"><span class="w">Get my free report</span><span class="n">Free report</span></a>
    <details class="menu"><summary>Menu</summary><div><a href="./#how">How it works</a><a href="services.html">Services</a><a href="plans.html">Build your plan</a><a href="calculator.html">Cash Leak Calculator</a><a href="start.html">Where to start</a><a href="book.html?src=site-menu">Free cash scan</a></div></details>
  </nav>
</div></header>
<script src="assets/site.js"></script>

{body}
<footer><div class="wrap">
  <span>© <span data-year>2026</span> One Moment Consultancy · Pune, India<br>We work alongside your chartered accountant. We do not provide statutory audit, tax filing, legal or SEBI-registered investment advice.</span>
  <span><a href="plans.html">Build your plan</a> · <a href="services.html">Services</a> · <a href="calculator.html">Calculator</a> · <a href="start.html">Where to start</a> · <a href="snapshot.html">Free report</a> · <a href="book.html?src=site-footer">Free cash scan</a><br>{" · ".join(f'<a href="for-{i["id"]}.html">{esc(i["label"])}</a>' for i in INDUSTRIES)}<br><a href="mailto:ishan.git12@gmail.com">Email us</a> · <a href="terms.html">Engagement terms</a> · <a href="privacy.html">Privacy notice</a></span>
</div></footer>
{"" if name in ("snapshot", "book", "plans") else '<a class="wa" id="waFloat" href="#" hidden>WhatsApp us</a>'}
<script>document.querySelectorAll('[data-year]').forEach((e) => {{ e.textContent = new Date().getFullYear(); }}); waFloat({js(title)});</script>
</body>
</html>
"""


HOW = {"monthly": "Monthly service", "project": "One-time project", "addon": "Add-on to a plan", "planproject": "Small project for plan clients"}
SOON = " We are still building this one, so we take no payment for it yet."


def service_row(s, g):
    li = lambda xs: "".join(f"<li>{esc(x)}</li>" for x in xs)
    plan = plan_with(s["id"])
    inplan = f"""<p>Already included in the <a href="plans.html#{plan['id']}">{esc(plan['name'])} plan</a>{'' if plan is PLANS[-1] else ' and every plan above it'}.</p>""" if plan else ""
    about = quote(('Tell me when this opens: ' if s.get('soon') else 'Interested in: ') + s['name'] + '.')
    first = f'<a class="btn" href="snapshot.html#about={about}">Start with a free report</a>' if s.get("soon") or s.get("onRequest") else f'<a class="btn" href="plans.html#add-{s["id"]}">Add to my plan</a>'
    return f"""<details class="svc" id="{s['id']}"><summary><b>{esc(s['name'])}</b><span>{esc(s['desc'])}</span><i>{fee(s)}<small>{'Coming soon · planned fee' if s.get('soon') else HOW[s['kind']]}</small></i></summary>
<div class="in"><div><h4>Does this sound familiar?</h4><ul>{li(s['pains'])}</ul></div><div><h4>How we can solve it</h4><ul>{li(s['solutions'])}</ul></div>
<div class="cov"><h4>The work it {'will take over' if s.get('soon') else 'takes over'}</h4><p>{esc(s['over'])}.</p></div>
<div class="cov"><h4>What the fee {'will cover' if s.get('soon') else 'covers'}</h4><p>{esc(s['covers'])}{SOON if s.get('soon') else ''}</p>{inplan}</div>
<div class="acts">{first}<a class="btn alt" href="book.html?src=svc-{g['id']}">Book a free cash scan</a></div></div></details>"""


def services_page():
    out = []
    for g in GROUPS:
        main = "".join(service_row(s, g) for s in g["services"] if not s.get("onRequest"))
        extra = "".join(service_row(s, g) for s in g["services"] if s.get("onRequest"))
        if extra:
            extra = f'<h4 class="req">For particular industries and situations, on request</h4>{extra}'
        out.append(f"""<section class="group" id="{g['id']}"><h3 class="sec">{esc(g['title'])}</h3><p class="secsub" style="margin-bottom:14px"><b>{esc(g['hook'])}</b> {esc(g['desc'])}</p>
<p class="ex">{esc(g['example'])}</p>{main}{extra}</section>""")
    jump = "".join(f'<a href="#{g["id"]}">{esc(g["title"])}</a>' for g in GROUPS)
    return f"""<main class="page"><div class="wrap">
<h1>What do you want to fix?</h1>
<p class="lede">Pick the problem that keeps you up at night. If you are not sure, <a href="start.html">answer four questions</a> and we will point you to one place to start.</p>
<p class="feenote"><b>All fees exclude GST.</b> Want several of these? A <a href="plans.html">monthly plan</a> costs less than buying them one by one. Add-ons are only for clients on a plan, because the plan already pays for the data connection.</p>
<nav class="jump" aria-label="Service groups">{jump}</nav>
{''.join(out)}
<p class="hint" style="margin:28px 0 40px">Fees exclude GST and cover the scope shown. If your business needs more, we agree the price in writing after the free scan, before you pay anything. WhatsApp message charges are billed at cost.</p>
</div></main>
<script>
function openHash() {{ const d = document.getElementById(decodeURIComponent(location.hash.slice(1))); if (d && d.tagName === 'DETAILS') {{ d.open = true; d.scrollIntoView(); }} }}
addEventListener('hashchange', openHash); openHash();
</script>
"""


def plan_cards():
    out = []
    for p in PLANS:
        li = "".join(f"<li>{esc(x)}</li>" for x in p["gets"])
        out.append(f"""<div class="plan" id="{p['id']}"><h2>{esc(p['name'])}</h2><p class="for">For turnover of {esc(p['turnover'])}</p>
<p class="amt">{rs(p['monthly'])}<small>a month</small></p><p class="once">+ {rs(p['oneTime'])} one-time set-up</p>
<p class="line">{esc(p['line'])}</p><ul>{li}</ul><a class="btn" href="plans.html#{p['id']}">Start from {esc(p['name'])}</a></div>""")
    return "".join(out)


def ready_plans():
    """The four plans as buttons at the top of the plan builder"""
    return "".join(f"""<button type="button" data-plan="{p['id']}" aria-pressed="false"><em></em><b>{esc(p['name'])}</b><span>{esc(p['line'])}</span><strong>{rs(p['monthly'])}<small> a month</small></strong><small>Turnover {esc(p['turnover'])}</small></button>""" for p in PLANS)


def picks():
    """Every service a visitor can tick in the plan builder. On-request services stay on the services page."""
    def card(s):
        price = f"{rs(s['monthly'])} a month" if s["monthly"] else rs(s["oneTime"]) + " one-time"
        sub = f"+ {rs(s['oneTime'])} one-time" if s["monthly"] else ""
        if s.get("soon"):
            return f"""<div class="svcpick soon"><div><b>{esc(s['name'])}</b><span>{esc(s['desc'])}</span><span class="over"><strong>{'Will take over' if s.get('soon') else 'Takes over'}:</strong> {lower(s['over'])}</span></div><i>Coming soon</i></div>"""
        tag = '<u>Only with a plan</u>' if s["kind"] in ("addon", "planproject") else ""
        return f"""<label class="svcpick"><input type="checkbox" value="{s['id']}"><div><b>{esc(s['name'])}</b><span>{esc(s['desc'])}</span><span class="over"><strong>{'Will take over' if s.get('soon') else 'Takes over'}:</strong> {lower(s['over'])}</span>{tag}<u class="in"></u></div><i>{price}<small>{sub}</small></i></label>"""
    out = []
    for g in GROUPS:
        shown = [s for s in g["services"] if not s.get("onRequest") and s["monthly"]]
        if g["id"] != "grow":
            out.append(f"""<details class="once"{' open' if g is GROUPS[0] else ''}><summary>{esc(g['title'])}<em></em><small>{esc(g['hook'])}</small></summary>{''.join(card(s) for s in sorted(shown, key=lambda s: bool(s.get('soon'))))}</details>""")
    once = [s for g in GROUPS for s in g["services"] if not s.get("onRequest") and not s["monthly"]]
    grow = [s for g in GROUPS if g["id"] == "grow" for s in g["services"] if not s.get("onRequest") and s["monthly"]]
    out.append(f"""<details class="once"><summary>One-time projects and yearly planning<em></em><small>Studies, models and plans you buy once.</small></summary>{''.join(card(s) for s in once + grow)}</details>""")
    return "".join(out)


def industry_page(i):
    probs = "".join(f"""<li><b>{esc(p)}</b><span>{esc(ALL[sid]['desc'])} <a href="services.html#{sid}">{esc(ALL[sid]['name'])}</a>{' (coming soon)' if ALL[sid].get('soon') else ' (on request)' if ALL[sid].get('onRequest') else ''}</span></li>""" for p, sid in i["problems"])
    b = next((x for x in BENCH if x["name"] == i["bench"]), None)
    bench = f"""<section class="band"><div class="wrap two"><div><h3 class="sec">How do you compare?</h3><p>Large listed distributors collect from customers in about <b>{b['debtor']} days</b> and hold about <b>{b['inventory']} days</b> of stock. They are bigger than most owner-run firms, so treat this as a yardstick, not a target.</p><p class="hint">Average of {esc(b['cos'])}. Latest annual figures, Screener.in, December 2026.</p></div>
<div><h3 class="sec">See your own gap</h3><p>Enter your turnover and collection days to see the cash you could free.</p><a class="btn" href="calculator.html">Open the calculator</a></div></div></section>""" if b else ""
    snap = "snapshot.html#industry=" + quote(i["industry"])
    note = f'<p class="hint">{esc(i["note"])}</p>' if i.get("note") else ""
    return f"""<main>
<section class="hero solo"><div class="wrap"><div class="eyebrow">{esc(i['label'])}</div><h1>{i['h1']}</h1><p class="lede">{esc(i['lede'])}</p>
<div class="acts"><a class="btn" href="{snap}">Get my free industry report</a><a class="btn alt" href="book.html?src=for-{i['id']}">Book a free cash scan</a></div>
<div class="stamp">The reports are free. The industry overview arrives {OVERVIEW_TIME}. We work on the accounting data you already have.</div></div></section>
<section class="band"><div class="wrap"><h3 class="sec">Does this sound familiar?</h3><p class="secsub">Four problems we work on.</p><ul class="services">{probs}</ul>{note}</div></section>
{bench}
<section class="band"><div class="wrap"><h3 class="sec">What it costs</h3><p class="secsub">Monthly plans start at {rs(PLANS[0]['monthly'])} a month plus {rs(PLANS[0]['oneTime'])} one-time, excluding GST. That usually makes sense from about ₹7 Cr turnover. If you are smaller, the reports and calculator are free to use.</p>
<div class="acts"><a class="btn" href="plans.html">Build your plan</a><a class="btn alt" href="calculator.html">Calculate what is stuck</a></div></div></section>
</main>
"""


def home_groups():
    return "".join(f"""<li><b><a href="services.html#{g['id']}">{esc(g['title'])}</a></b><span>{esc(g['hook'])} {esc(g['desc'])}</span></li>""" for g in GROUPS)


OUT.mkdir(exist_ok=True)
for name in PAGES:
    if name == "services":
        body = services_page()
    elif name.startswith("for-"):
        body = industry_page(next(i for i in INDUSTRIES if f"for-{i['id']}" == name))
    else:
        body = (ROOT / f"src/{name}.html").read_text(encoding="utf-8")
        body = body.replace("/*BENCH*/", js(BENCH)).replace("/*PLANS*/", js(bands())).replace("<!--GROUPS-->", home_groups())
        body = body.replace("<!--PLANS-->", plan_cards()).replace("<!--READY-->", ready_plans()).replace("<!--PICKS-->", picks())
        body = body.replace("/*PRICES*/", js({k: {"name": s["name"], "kind": s["kind"], "m": s["monthly"], "o": s["oneTime"], "over": s["over"], "soon": bool(s.get("soon"))} for k, s in ALL.items()}))
        body = body.replace("<!--INDUSTRIES-->", "".join(f'<a href="for-{i["id"]}.html">{esc(i["label"])}</a>' for i in INDUSTRIES))
        body = body.replace("/*SERVICES*/", js({k: {"name": s["name"], "desc": s["desc"], "kind": s["kind"], "fee": fee(s)} for k, s in ALL.items()}))
    for k, v in {"OVERVIEW_TIME": OVERVIEW_TIME, "REPORT_TIME": REPORT_TIME, "PRIVACY_LINE": PRIVACY_LINE, "RBI_RATE": str(RBI_RATE), "INDUSTRY_LIST": js(INDUSTRY_LIST)}.items():
        body = body.replace("{" + k + "}", v)
    if not GUARANTEE:
        body = re.sub(r"<!--G-->.*?<!--/G-->", "", body, flags=re.S)
    (OUT / f"{name}.html").write_text(shell(name, body.replace("<!--G-->", "").replace("<!--/G-->", "")), encoding="utf-8")

urls = "".join(f"<url><loc>{SITE}{'' if n == 'index' else n + '.html'}</loc></url>" for n in PAGES if n != "404")
(OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n', encoding="utf-8")
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n", encoding="utf-8")
if OUT != ROOT:
    shutil.copytree(ROOT / "assets", OUT / "assets", dirs_exist_ok=True)
    shutil.copy(ROOT / "share.png", OUT)
    (OUT / "_headers").write_text("/*\n  X-Frame-Options: DENY\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n", encoding="utf-8")
print(f"Built {len(PAGES)} pages, {len(ALL)} services.")

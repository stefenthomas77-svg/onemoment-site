"""Builds the website: python3 build.py   (no packages needed)

Edit data/services.json to add, change or remove a service, and src/ for page text. The .html files in the
root are the output that GitHub Pages serves, so never edit those by hand.
"""
import html, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
SITE = "https://stefenthomas77-svg.github.io/onemoment-site/"
GROUPS = json.loads((ROOT / "data/services.json").read_text(encoding="utf-8"))
BENCH = json.loads((ROOT / "data/benchmarks.json").read_text(encoding="utf-8"))
ALL = {s["id"]: s for g in GROUPS for s in g["services"]}
esc = html.escape
js = lambda x: json.dumps(x, ensure_ascii=False).replace("</", "<\\/")

PAGES = {  # file: (title, description)
    "index": ("One Moment Consultancy: finance automation for owner-run businesses", "Get paid faster, know your real profit and see your numbers every morning. Finance automation on top of your Tally data, for distributors, dealers and manufacturers in India."),
    "snapshot": ("Find where your cash is stuck: free industry snapshot", "Free industry snapshot for Indian businesses, usually within an hour. See the cash problems typical in your industry and what they cost in rupees."),
    "services": ("Services and prices", "Finance automation, cash control, profit control and dashboards for businesses with ₹5 Cr or more in turnover. See what each service fixes and what it costs."),
    "calculator": ("Cash Leak Calculator", "Work out how much cash is stuck with your customers and what it costs you in interest. Three numbers, 30 seconds, free."),
    "start": ("Where to start", "Four questions to find the finance service likely to pay off first for your business."),
    "book": ("Book your free cash scan", "A free 45-minute online scan of your own numbers. Read-only, NDA signed first."),
    "terms": ("Engagement terms", "How One Moment Consultancy works with clients: scope, fees, notice and guarantee."),
    "privacy": ("Privacy notice", "What One Moment Consultancy collects, why, and your rights."),
}


def shell(name, body):
    title, desc = PAGES[name]
    full = title if "One Moment" in title else f"{title} | One Moment Consultancy"
    url = SITE + ("" if name == "index" else f"{name}.html")
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<!-- Built by build.py. Edit src/ or data/, not this file. -->
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full)}</title>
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
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,600;0,9..144,700;1,9..144,600&family=IBM+Plex+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/site.css">
</head>
<body>

<header class="top"><div class="wrap">
  <a class="mark" href="./">One Moment<small>Consultancy</small></a>
  <nav aria-label="Main">
    <a class="link" href="services.html">Services</a>
    <a class="link" href="calculator.html">Calculator</a>
    <a class="link" href="book.html?src=site-nav">Free cash scan</a>
    <a class="cta" href="snapshot.html#request">Get my free snapshot</a>
  </nav>
</div></header>
<script src="assets/site.js"></script>

{body}
<footer><div class="wrap">
  <span>© <span data-year>2026</span> One Moment Consultancy · Pune, India<br>We work alongside your chartered accountant. We do not provide statutory audit, tax filing, legal or SEBI-registered investment advice.</span>
  <span><a href="services.html">Services</a> · <a href="calculator.html">Calculator</a> · <a href="start.html">Where to start</a> · <a href="snapshot.html">Free snapshot</a> · <a href="book.html?src=site-footer">Free cash scan</a><br><a href="mailto:ishan.git12@gmail.com">Email us</a> · <a href="terms.html">Engagement terms</a> · <a href="privacy.html">Privacy notice</a></span>
</div></footer>
<script>document.querySelectorAll('[data-year]').forEach((e) => {{ e.textContent = new Date().getFullYear(); }});</script>
</body>
</html>
"""


def services_page():
    from urllib.parse import quote
    out = []
    for g in GROUPS:
        rows = []
        for s in g["services"]:
            li = lambda xs: "".join(f"<li>{esc(x)}</li>" for x in xs)
            rows.append(f"""<details class="svc" id="{s['id']}"><summary><b>{esc(s['name'])}</b><span>{esc(s['desc'])}</span><i>{esc(s['price'].rstrip('*'))}</i></summary>
<div class="in"><div><h4>Does this sound familiar?</h4><ul>{li(s['pains'])}</ul></div><div><h4>How we can solve it</h4><ul>{li(s['solutions'])}</ul></div>
<div class="acts"><a class="btn" href="snapshot.html#about={quote('Interested in: ' + s['name'] + '.')}">Start with a free snapshot</a><a class="btn alt" href="book.html?src=svc-{g['id']}">Book a free cash scan</a></div></div></details>""")
        out.append(f"""<section class="group" id="{g['id']}"><h3 class="sec">{esc(g['title'])}</h3><p class="secsub" style="margin-bottom:14px"><b>{esc(g['hook'])}</b> {esc(g['desc'])}</p>
<p class="ex">{esc(g['example'])}</p>{''.join(rows)}</section>""")
    jump = "".join(f'<a href="#{g["id"]}">{esc(g["title"])}</a>' for g in GROUPS)
    return f"""<main class="page"><div class="wrap">
<h1>What do you want to fix?</h1>
<p class="lede">Pick the problem that keeps you up at night. If you are not sure, <a href="start.html">answer four questions</a> and we will point you to one service.</p>
<nav class="jump" aria-label="Service groups">{jump}</nav>
{''.join(out)}
<p class="hint" style="margin:28px 0 40px">Prices are starting points and exclude GST. Your final price depends on business size and scope, and is agreed in writing after the free scan. Monthly services also carry a one-time set-up fee from ₹50,000.</p>
</div></main>
<script>
function openHash() {{ const d = document.getElementById(decodeURIComponent(location.hash.slice(1))); if (d && d.tagName === 'DETAILS') {{ d.open = true; d.scrollIntoView(); }} }}
addEventListener('hashchange', openHash); openHash();
</script>
"""


def home_groups():
    return "".join(f"""<li><b><a href="services.html#{g['id']}">{esc(g['title'])}</a></b><span>{esc(g['hook'])} {esc(g['desc'])}</span></li>""" for g in GROUPS)


for name in PAGES:
    if name == "services":
        body = services_page()
    else:
        body = (ROOT / f"src/{name}.html").read_text(encoding="utf-8")
        body = body.replace("/*BENCH*/", js(BENCH)).replace("<!--GROUPS-->", home_groups())
        body = body.replace("/*SERVICES*/", js({k: {f: s[f] for f in ("name", "desc", "price")} for k, s in ALL.items()}))
    (ROOT / f"{name}.html").write_text(shell(name, body), encoding="utf-8")
print(f"Built {len(PAGES)} pages, {len(ALL)} services.")

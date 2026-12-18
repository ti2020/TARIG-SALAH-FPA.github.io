#!/usr/bin/env python3
"""Build the portfolio website from data/profile.json and data/models/*.json.

Usage:  python3 tools/build_site.py   ->  writes index.html, models.html, about.html, models/ at the repo root

Add a model: copy data/models/henderson-manufacture.json, fill it in, rebuild.
Practice models without a case study yet come from models.json.
"""
import html
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT  # GitHub Pages serves the repository root
e = html.escape
SCEN = [("Best", "var(--best)"), ("Base", "var(--gold)"), ("Worse", "var(--worse)")]


def load():
    profile = json.loads((ROOT / "data/profile.json").read_text(encoding="utf-8"))
    cases = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "data/models").glob("*.json"))]
    cases.sort(key=lambda c: c.get("order", 99))
    listing = json.loads((ROOT / "models.json").read_text(encoding="utf-8"))
    done = {c["listing_name"] for c in cases}
    practice = [m for m in listing if m["name"] not in done]
    return profile, cases, practice


def fmt(v):
    return f"{v:,.0f}" if abs(v) >= 100 else f"{v:,.1f}"


def chart(case, metric, height=300, width=640):
    """Static SVG line chart, one line per scenario, labels at line ends."""
    s = case["series"]
    years, data = s["years"], s[metric]
    W, H, L, R, T, B = width, height, 48, 92, 16, 30
    vals = [v for k in data for v in data[k]]
    lo, hi = min(0, min(vals)), max(vals) * 1.08
    x = lambda i: L + i * (W - L - R) / (len(years) - 1)
    y = lambda v: T + (hi - v) * (H - T - B) / (hi - lo)
    f0 = years.index(case["forecast"][0])
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{e(case["name"])} {e(metric)} by scenario">']
    out.append(f'<rect x="{x(f0) - (x(1) - x(0)) / 2:.1f}" y="{T}" width="{W - R - x(f0) + (x(1) - x(0)) / 2:.1f}" height="{H - T - B}" class="fc"/>')
    out.append(f'<text x="{x(f0) - (x(1) - x(0)) / 2 + 6:.1f}" y="{T + 14}" class="lab">Forecast</text>')
    step = [1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000][0]
    for st in [1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000]:
        if (hi - lo) / st <= 5:
            step = st
            break
    t = (int(lo / step) - (1 if lo < 0 else 0)) * step
    while t <= hi:
        if t >= lo:
            out.append(f'<line x1="{L}" x2="{W - R}" y1="{y(t):.1f}" y2="{y(t):.1f}" class="{"zero" if t == 0 else "grid"}"/>')
            out.append(f'<text x="{L - 8}" y="{y(t) + 4:.1f}" class="ax" text-anchor="end">{t:,.0f}</text>')
        t += step
    for i, yr in enumerate(years):
        out.append(f'<text x="{x(i):.1f}" y="{H - 8}" class="ax" text-anchor="middle">{yr}</text>')
    ends = []
    for name, col in SCEN:
        pts = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(data[name]))
        out.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{3 if name == "Base" else 2.2}" stroke-linejoin="round"/>')
        ends.append([y(data[name][-1]), name, col, data[name][-1]])
    ends.sort()
    for k in range(1, len(ends)):  # keep end labels apart
        ends[k][0] = max(ends[k][0], ends[k - 1][0] + 15)
    for yy, name, col, v in ends:
        out.append(f'<text x="{W - R + 8}" y="{yy + 4:.1f}" class="end" fill="{col}">{name} {fmt(v)}</text>')
    out.append("</svg>")
    return "".join(out)


CSS = """
:root{color-scheme:dark;--bg:#0A1A3F;--deep2:#071331;--ink:#F4F1EA;--soft:#AEB8CF;--line:#24386A;--mist:#0E2150;--gold:#D4B06A;--green:#D4B06A;--deep:#D4B06A;--best:#8FB8FF;--worse:#F0957A;--flag:#F2C94C;--serif:"Fraunces",Georgia,serif}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16.5px/1.65 Inter,system-ui,sans-serif;overflow-x:clip;font-feature-settings:"tnum"}
h1,h2,h3,.brand{font-family:var(--serif);font-weight:300;line-height:1.05;margin:0}
h1{font-size:clamp(40px,6.6vw,84px);letter-spacing:-.025em}h2{font-size:clamp(28px,3.6vw,44px);letter-spacing:-.01em;margin-bottom:22px;line-height:1.15}h3{font-size:22px;font-weight:400;margin-bottom:6px}
h1 em{color:var(--gold);font-weight:300}
a{color:inherit}p{margin:0 0 12px}::selection{background:var(--gold);color:var(--deep2)}
.w{max-width:1240px;margin:0 auto;padding:0 clamp(18px,4vw,40px)}
header.top{border-bottom:1px solid var(--line);position:sticky;top:0;background:rgba(10,26,63,.94);backdrop-filter:blur(8px);z-index:5}
header.top .w{display:flex;align-items:center;gap:24px;height:70px}
.brand{font-size:22px;font-weight:400;text-decoration:none;margin-right:auto;letter-spacing:.01em}.brand b{color:var(--gold);font-weight:400}
nav a{text-decoration:none;color:var(--ink);opacity:.78;padding:10px 4px;font-size:14.5px}nav a:hover,nav a[aria-current]{opacity:1;color:var(--gold)}
nav{display:flex;gap:22px;flex-wrap:wrap}
.btn{display:inline-flex;align-items:center;min-height:48px;padding:0 22px;background:var(--gold);color:var(--deep2);text-decoration:none;font-weight:600;font-size:14.5px;letter-spacing:.02em;border:1px solid var(--gold)}
.btn:hover{background:#EBCB8B}
.btn.alt{background:transparent;color:var(--gold)}.btn.alt:hover{background:rgba(212,176,106,.1)}
.btn:focus-visible,a:focus-visible{outline:2px solid var(--gold);outline-offset:3px}
section{padding:clamp(56px,8vw,104px) 0}
.eyebrow{display:flex;gap:16px;align-items:center;margin-bottom:22px;font-size:12px;letter-spacing:.28em;text-transform:uppercase;color:var(--soft)}
.eyebrow i{font-family:var(--serif);font-style:normal;color:var(--gold);font-size:18px;letter-spacing:0}.eyebrow:before{content:"";order:1;width:48px;height:1px;background:var(--gold)}.eyebrow span{order:2}
.kicker{font-size:12px;letter-spacing:.3em;text-transform:uppercase;color:var(--gold)}
.hero{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:clamp(28px,5vw,64px);align-items:end;padding:clamp(56px,9vw,120px) 0 clamp(40px,6vw,72px)}
.hero h1{margin-top:24px}
.lede{font-size:clamp(17px,1.6vw,19px);color:var(--soft);max-width:36em;margin:18px 0 26px;line-height:1.75}
.row{display:flex;gap:12px;flex-wrap:wrap}
.fig{background:var(--deep2);border:1px solid var(--line);padding:clamp(18px,2.6vw,32px)}
.fig h3{font-size:14px;font-family:Inter,sans-serif;font-weight:500;letter-spacing:.18em;text-transform:uppercase;color:var(--soft)}.fig .note{font-size:13.5px;color:var(--soft);margin:4px 0 12px}
svg{width:100%;height:auto;display:block;overflow:visible}
svg .grid{stroke:var(--line);stroke-width:1}svg .zero{stroke:var(--soft);stroke-width:1}
svg .ax{fill:var(--soft);font-size:12.5px}svg .lab{fill:var(--gold);font-size:11.5px;letter-spacing:.12em;text-transform:uppercase}svg .end{font-size:13px;font-weight:600}
svg .fc{fill:rgba(212,176,106,.06)}
.band{border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.band .w{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:24px;padding-block:clamp(28px,4vw,44px)}
.band .w>div{border-right:1px solid var(--line);padding-right:20px}.band .w>div:last-child{border-right:0}
.band b{display:block;font-family:var(--serif);font-weight:300;color:var(--gold);font-size:clamp(38px,4.6vw,56px);line-height:1}
.band span{display:block;margin-top:10px;font-size:14px;color:var(--soft);max-width:22em;line-height:1.55}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,330px),1fr));gap:20px}
.card{border:1px solid var(--line);outline:1px solid var(--line);outline-offset:-8px;padding:38px 30px;text-decoration:none;display:flex;flex-direction:column;gap:12px;align-items:center;text-align:center;background:var(--deep2);transition:border-color .2s,outline-color .2s}
.card:hover{border-color:var(--gold);outline-color:rgba(212,176,106,.5)}
.card h3{font-size:28px;line-height:1.15}.card h3:after{content:"";display:block;width:40px;height:1px;background:var(--gold);margin:16px auto 0}
.card p{font-size:14.5px;color:var(--soft);display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden;margin:0}
.card .meta{font-size:11.5px;letter-spacing:.16em;text-transform:uppercase}
.meta{font-size:13.5px;color:var(--soft)}
.chips{display:flex;gap:8px 14px;flex-wrap:wrap;justify-content:inherit}.chip{font-size:11.5px;letter-spacing:.2em;text-transform:uppercase;color:var(--gold);font-weight:500}
.card .chips{justify-content:center}
.steps{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:0;counter-reset:s;border-top:1px solid var(--line)}
.steps div{padding:26px 22px 8px 0;counter-increment:s}.steps div:before{content:counter(s,upper-roman);display:block;font-family:var(--serif);color:var(--gold);font-size:20px;margin-bottom:10px}
.steps b{display:block;font-family:var(--serif);font-weight:400;font-size:21px;margin-bottom:6px}.steps p{font-size:14.5px;color:var(--soft);margin:0}
.jobs{display:grid;gap:0}.job{display:grid;grid-template-columns:72px minmax(0,1fr) auto;gap:20px;align-items:center;padding:22px 0;border-top:1px solid var(--line)}
.job h3{font-size:24px}.job .when{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--gold)}
.logo{width:72px;height:52px;background:#F4F1EA;display:grid;place-items:center;overflow:hidden;font-family:var(--serif);color:var(--deep2);font-size:18px}
.logo img{max-width:62px;max-height:42px}
.creds{display:grid;grid-template-columns:minmax(0,1fr);gap:0}
.cred{border-top:1px solid var(--line);padding:14px 0;display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 16px}.cred b{font-weight:500}.cred .meta{grid-row:2}.cred a{font-size:13px;color:var(--gold);grid-row:1/3;grid-column:2;align-self:center}
footer{background:var(--deep2);border-top:1px solid var(--gold);padding:56px 0}
footer .w{display:flex;gap:32px;flex-wrap:wrap;justify-content:space-between}footer a{color:var(--gold)}
footer small{color:var(--soft)}
.two{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(24px,4vw,56px)}
.map{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:0;border-top:1px solid var(--line)}
.map div{border-right:1px solid var(--line);padding:16px 14px 6px;font-size:13.5px;color:var(--soft)}.map div:last-child{border-right:0}
.map b{display:block;color:var(--ink);font-family:var(--serif);font-weight:400;font-size:19px;margin-bottom:4px}.map div.core b{color:var(--gold)}
table{width:100%;border-collapse:collapse;font-size:15px}th,td{text-align:left;padding:11px 10px 11px 0;border-bottom:1px solid var(--line);vertical-align:top}th{color:var(--soft);font-weight:500;font-size:12px;letter-spacing:.12em;text-transform:uppercase}
td.n,th.n{text-align:right}
.checks{display:grid;gap:0}.chk{display:grid;grid-template-columns:28px minmax(0,1fr);gap:12px;padding:16px 0;border-top:1px solid var(--line)}
.chk i{width:22px;height:22px;border:1px solid var(--gold);border-radius:50%;display:grid;place-items:center;font-style:normal;color:var(--gold);font-size:12px}
.flag i{border-color:var(--flag);color:var(--flag)}.chk b{display:block;font-weight:500}.chk span{font-size:14.5px;color:var(--soft)}
.q{font-size:clamp(21px,2.4vw,28px);line-height:1.45;max-width:36em;font-family:var(--serif);font-weight:300;font-style:italic}
ul.f{padding-left:0;margin:0;list-style:none;counter-reset:f}ul.f li{counter-increment:f;display:grid;grid-template-columns:34px minmax(0,1fr);padding:14px 0;border-top:1px solid var(--line)}ul.f li:before{content:counter(f);font-family:var(--serif);color:var(--gold);font-size:22px;line-height:1.2}
.plist{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,240px),1fr));gap:0 24px}
.pm{border-top:1px solid var(--line);padding:14px 0;display:flex;justify-content:space-between;gap:10px;align-items:center;text-decoration:none}
.pm span:first-child{font-family:var(--serif);font-size:18px}.pm a{font-size:13px;color:var(--gold);white-space:nowrap}
.scroll{overflow-x:auto}.narrow{display:none}@media(max-width:700px){.wide{display:none}.narrow{display:block}}
.crumb{font-size:12px;letter-spacing:.2em;text-transform:uppercase;color:var(--soft);text-decoration:none}.crumb:hover{color:var(--gold)}
.case-head{text-align:center}.case-head .q,.case-head .lede{margin-left:auto;margin-right:auto}.case-head .chips{justify-content:center}
.cta{border:1px solid var(--gold);padding:clamp(24px,3vw,40px);display:flex;flex-wrap:wrap;gap:20px;justify-content:space-between;align-items:center}
.closing{text-align:center;border-top:1px solid var(--gold)}.closing h2{margin-bottom:14px}
@media(max-width:900px){.hero,.two{grid-template-columns:minmax(0,1fr)}.steps{grid-template-columns:minmax(0,1fr)}.map{grid-template-columns:repeat(3,minmax(0,1fr))}.map div{border-bottom:1px solid var(--line)}.band .w{grid-template-columns:repeat(2,minmax(0,1fr))}.band .w>div{border-right:0}}
@media(max-width:600px){.band .w{grid-template-columns:minmax(0,1fr)}.map{grid-template-columns:repeat(2,minmax(0,1fr))}.job{grid-template-columns:56px minmax(0,1fr)}.job .when{grid-column:2}.logo{width:56px;height:44px}nav{gap:12px}header.top .w{gap:12px;height:auto;padding-block:12px;flex-wrap:wrap}}
@media print{header.top,footer,.btn{display:none}body{font-size:12pt}}
"""


def page(title, body, depth=0, current="", desc="", ar_href=None):
    up = "../" * depth
    nav = [("Models", "models.html"), ("About", "about.html"), ("CV", "cv/financial-modeler/cv.pdf")]
    links = "".join(
        f'<a href="{up}{h}"{" aria-current=page" if l == current else ""}>{l}</a>' for l, h in nav)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#0A1A3F">
<title>{e(title)}</title>
<meta name="claude:search" content="Personal portfolio website of a financial modeller. Visitors browse case studies of three-statement financial models with scenario charts, assumptions and integrity checks, plus experience and credentials. Deep navy pages with warm white type, gold hairlines and a serif display face, like an investment-bank annual report; models appear as deal-tombstone cards.">
<meta name="description" content="{e(desc or title)}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc or title)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300;0,9..144,400;1,9..144,300&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}assets/site.css"></head><body>
<header class="top"><div class="w"><a class="brand" href="{up}index.html">Tarig Salah <b>Elmubark</b></a><nav>{links}{f'<a href="{up}{ar_href}" lang="ar">العربية</a>' if ar_href else ''}</nav></div></header>
<main>{body}</main>
{FOOT.replace("{up}", up)}
</body></html>"""


FOOT = ""
PERSON = {}
REDIRECTS = {"portfolio.html": "models.html", "library.html": "models.html", "quotes.html": "index.html", "community.html": "index.html", "about_vimeo.html": "about.html"}


def case_card(c, up=""):
    last = c["series"]["EBITDA"]["Base"][-1]
    return f"""<a class="card" href="{up}models/{c['slug']}.html">
<div class="chips"><span class="chip">{e(c['sector'])}</span></div>
<h3>{e(c['name'])}</h3><p>{e(c['question'])}</p>
<div class="meta">{e(c['type'])}, forecast {c['forecast'][0]} to {c['forecast'][-1]} · Base, best and worse cases · Reviewed</div></a>"""


def build():
    global FOOT
    profile, cases, practice = load()
    p = profile["person"]
    PERSON.update(p)
    FOOT = f"""<footer><div class="w"><div><div class="brand" style="font-size:28px">Tarig Salah <b>Elmubark</b></div>
<small>Financial modeller · {e(p['location'])}</small></div>
<div><p>{e(p['email'])}<br>{e(p['phone'])}</p><p><a href="{e(p['linkedin'])}">{e(p['linkedin_label'])}</a></p></div></div></footer>"""
    shutil.rmtree(OUT / "models", ignore_errors=True)
    (OUT / "models").mkdir(parents=True, exist_ok=True)
    (OUT / "assets/logos").mkdir(parents=True, exist_ok=True)
    (OUT / "assets/site.css").write_text(CSS.strip(), encoding="utf-8")
    if (ROOT / "tarig-profile.jpg").exists():
        shutil.copy(ROOT / "tarig-profile.jpg", OUT / "assets/tarig.jpg")

    hero = cases[0]
    total = len(cases) + len(practice)
    exp = [x for x in profile["experience"] if not x.get("hidden")]
    creds = [c for c in profile["certifications"] if not c.get("hidden")]

    def logo(x, up=""):
        f = ROOT / x.get("logo", "")
        if x.get("logo") and f.exists():
            return f'<div class="logo"><img src="{up}assets/logos/{f.name}" alt="{e(x["company"])} logo"></div>'
        return f'<div class="logo">{e("".join(w[0] for w in x["company"].split()[:2]))}</div>'

    jobs = "".join(f"""<div class="job">{logo(x)}<div><h3>{e(x['role'])}</h3><div class="meta">{e(x['company'])} · {e(x['location'])}</div></div>
<div class="meta when">{e(x['start'])} to {e(x['end'])}</div></div>""" for x in exp)
    credhtml = "".join(f"""<div class="cred"><b>{e(c['name'])}</b><div class="meta">{e(c['issuer'])}</div>{f'<a href="{e(c["url"])}">Verify</a>' if c.get('url') else ''}</div>""" for c in creds)

    body = f"""<div class="w hero"><div>
<h1>Financial models that survive a reviewer.</h1>
<p class="lede">I'm Tarig Salah, an Advanced Financial Modeler (FMI) and CMA based in Riyadh. Every model here is shown the way a reviewer checks it: the question, the structure, the scenarios and the checks it passes.</p>
<div class="row"><a class="btn" href="models.html">See the models</a><a class="btn alt" href="cv/financial-modeler/cv.pdf">Download CV</a></div></div>
<div class="fig"><h3>{e(hero['name'])}: {e(hero['headline_chart'])} under three scenarios</h3><p class="note">{e(hero['units'])}, {hero['series']['years'][0]} to {hero['series']['years'][-1]}. A 4% price move separates best from worse.</p>
{chart(hero, hero['headline_chart'], 330)}</div></div>
<div class="band"><div class="w">
<div><b>{total}</b><span>financial models built to the Financial Modeling Institute standard</span></div>
<div><b>7%</b><span>product-line margin gain across 72 products at Star Food</span></div>
<div><b>1 of 4</b><span>Advanced Financial Modelers recognised by FMI in Sudan</span></div></div></div>
<section><div class="w"><h2>Case studies</h2><div class="cards">{"".join(case_card(c) for c in cases)}</div>
<p class="meta" style="margin-top:16px"><a href="models.html">All {total} models</a></p></div></section>
<section style="padding-top:0"><div class="w"><h2>How every model is reviewed</h2><div class="steps">
<div><b>The question</b><p>What decision the model supports, in two sentences.</p></div>
<div><b>The map</b><p>Inputs, scenarios, calculations and outputs on separate sheets.</p></div>
<div><b>The drivers</b><p>The few assumptions that move the answer, stated plainly.</p></div>
<div><b>The cases</b><p>Base, best and worse on one switch, charted side by side.</p></div>
<div><b>The checks</b><p>Balance, cash, hard-codes and units, each marked pass or flag.</p></div></div></div></section>
<section style="padding-top:0"><div class="w two"><div><h2>Experience</h2><div class="jobs">{jobs}</div></div>
<div><h2>Credentials</h2><div class="creds">{credhtml}</div></div></div></section>"""
    (OUT / "index.html").write_text(page("Tarig Salah, financial modeller", body, ar_href="ar/index.html", desc="Financial model case studies by Tarig Salah, AFM and CMA, Riyadh."), encoding="utf-8")

    plist = "".join(f"""<div class="pm"><span>{e(m['name'].title())}</span><a href="{e(m['video'].split('?')[0].replace('/embed/', '/watch?v='))}">Walkthrough</a></div>""" for m in practice)
    lede = (f"{len(cases)} full case studies and {len(practice)} practice models from FMI exam preparation. Case studies are added as each model passes review."
            if practice else f"{len(cases)} financial models, each reviewed, corrected and recalculated, with the printout and the checks that were run.")
    psec = (f"""<section style="padding-top:0"><div class="w"><h2>Practice models</h2><p class="meta">Each has a recorded walkthrough. Case studies to follow.</p><div class="plist">{plist}</div></div></section>""" if practice else "")
    body = f"""<section><div class="w"><h1>Models</h1><p class="lede">{lede}</p>
<div class="cards">{"".join(case_card(c) for c in cases)}</div></div></section>
{psec}"""
    (OUT / "models.html").write_text(page("Models · Tarig Salah", body, current="Models"), encoding="utf-8")

    for c in cases:
        core = {"Model", "Scenarios"}
        smap = "".join(f'<div class="{"core" if s["name"] in core else ""}"><b>{e(s["name"])}</b>{e(s["role"])}</div>' for s in c["sheets"])
        arows = "".join(f"<tr><td>{e(a)}</td><td>{e(b)}</td></tr>" for a, b in c["assumptions"])
        yrs = c["series"]["years"]
        trows = ""
        for metric in ["Revenue", "EBITDA", "Net income"]:
            for sc, _ in SCEN:
                trows += f"<tr><td>{metric if sc == 'Best' else ''}</td><td>{sc}</td>" + "".join(f'<td class="n">{fmt(v)}</td>' for v in c["series"][metric][sc]) + "</tr>"
        checks = "".join(f'<div class="chk {k["status"]}"><i>{"✓" if k["status"] == "pass" else "!"}</i><div><b>{e(k["name"])}</b><span>{e(k["detail"])}</span></div></div>' for k in c["checks"])
        dl = []
        if c["downloads"].get("pdf"):
            dl.append(f'<a class="btn" href="../{e(c["downloads"]["pdf"])}">Model printout (PDF)</a>')
        subj = f"Excel model request: {c['name']}".replace(" ", "%20").replace(":", "%3A")
        dl.append(f'<a class="btn alt" href="mailto:{e(PERSON["email"])}?subject={subj}">Request the Excel file</a>')
        if c["downloads"].get("video"):
            dl.append(f'<a class="btn alt" href="{e(c["downloads"]["video"])}">Video walkthrough</a>')
        npass = sum(1 for k in c["checks"] if k["status"] == "pass")
        log = ""
        if c.get("review_log"):
            log = '<section style="padding-top:0"><div class="w"><h2>Fixed in review</h2><ul class="f">' + "".join(f"<li>{e(x)}</li>" for x in c["review_log"]) + "</ul></div></section>"
        body = f"""<section style="padding-bottom:32px"><div class="w"><a class="crumb" href="../models.html">Models</a>
<div class="chips" style="margin:14px 0"><span class="chip">{e(c['type'])}</span><span class="chip">{e(c['sector'])}</span><span class="chip">{e(c['standard'])}</span></div>
<h1>{e(c['name'])}</h1><p class="q" style="margin-top:18px">{e(c['question'])}</p><p class="lede" style="margin-bottom:0">{e(c['summary'])}</p></div></section>
<div class="w"><div class="fig"><h3>{e(c['headline_chart'])} by scenario</h3><p class="note">{e(c['units'])}. Shaded years are forecast.</p><div class="wide">{chart(c, c['headline_chart'], 360, 1160)}</div><div class="narrow">{chart(c, c['headline_chart'], 300, 420)}</div></div></div>
<section><div class="w two"><div><h2>What the model shows</h2><ul class="f">{"".join(f"<li>{e(x)}</li>" for x in c['findings'])}</ul></div>
<div class="fig"><h3>Revenue by scenario</h3><p class="note">{e(c['units'])}</p>{chart(c, 'Revenue', 300, 520)}</div></div></section>
<section style="padding-top:0"><div class="w"><h2>Model map</h2><div class="map">{smap}</div></div></section>
<section style="padding-top:0"><div class="w two"><div><h2>Key assumptions</h2><table><tbody>{arows}</tbody></table></div>
<div><h2>Review checks</h2><p class="meta">{npass} of {len(c['checks'])} passed. Each check was run on the model file itself.</p><div class="checks">{checks}</div></div></div></section>
{log}<section style="padding-top:0"><div class="w"><h2>Outputs</h2><div class="scroll"><table><thead><tr><th></th><th>Case</th>{"".join(f'<th class="n">{y}{"F" if y in c["forecast"] else "A"}</th>' for y in yrs)}</tr></thead><tbody>{trows}</tbody></table></div>
<p class="meta" style="margin-top:8px">{e(c['units'])}. A = actual, F = forecast.</p></div></section>
<section style="padding-top:0"><div class="w two"><div><h2>What I'd improve</h2><p>{e(c['improve'])}</p></div>
<div><h2>Files</h2><div class="row">{"".join(dl)}</div><p class="meta" style="margin-top:12px">Built {e(c['built'])}. The PDF printout is open to all; the working Excel file is shared on request ({e(PERSON["email"])}).</p></div></div></section>"""
        (OUT / "models" / f"{c['slug']}.html").write_text(page(f"{c['name']} · Tarig Salah", body, depth=1, current="Models", desc=c["question"]), encoding="utf-8")

    t = profile["targets"][profile["default_target"]]
    photo = '<img src="assets/tarig.jpg" alt="Tarig Salah" style="width:100%;border-radius:18px;aspect-ratio:4/5;object-fit:cover">' if (OUT / "assets/tarig.jpg").exists() else ""
    full = "".join(f"""<div class="job">{logo(x)}<div><h3>{e(x['role'])}</h3><div class="meta">{e(x['company'])} · {e(x['location'])} · {e(x['start'])} to {e(x['end'])}</div>
<ul class="f" style="margin-top:8px">{"".join(f"<li>{e(b)}</li>" for b in x['bullets'])}</ul></div><div></div></div>""" for x in exp)
    roles = "".join(f'<a class="pm" href="cv/{k}/cv.pdf"><span>{e(v["title"])}</span><span class="meta">CV · PDF</span></a>' for k, v in profile["targets"].items())
    body = f"""<section><div class="w hero" style="padding:0"><div><h1>About</h1><p class="lede">{e(t['summary'])}</p>
<div class="row"><a class="btn" href="cv/financial-modeler/cv.pdf">Download CV</a><a class="btn alt" href="{e(p['linkedin'])}">LinkedIn</a></div></div><div>{photo}</div></div></section>
<section style="padding-top:0"><div class="w"><h2>Experience</h2><div class="jobs">{full}</div></div></section>
<section style="padding-top:0"><div class="w"><h2>Credentials</h2><div class="creds">{credhtml}</div></div></section>
<section style="padding-top:0"><div class="w"><h2>CV for each role</h2><div class="plist">{roles}</div></div></section>"""
    (OUT / "about.html").write_text(page("About · Tarig Salah", body, current="About", ar_href="ar/about.html"), encoding="utf-8")
    build_ar(profile, cases, exp, creds, total, logo)
    # old page names keep working
    for old, new in REDIRECTS.items():
        (OUT / old).write_text(f'<!DOCTYPE html><meta charset="utf-8"><title>Moved</title><meta http-equiv="refresh" content="0; url={new}"><link rel="canonical" href="{new}"><a href="{new}">This page has moved.</a>', encoding="utf-8")
    print(f"site built: {len(cases)} case studies, {len(practice)} practice models")


def build_ar(profile, cases, exp, creds, total, logo):
    T = json.loads((ROOT / "data/i18n/ar.json").read_text(encoding="utf-8"))
    p = profile["person"]
    (OUT / "ar").mkdir(exist_ok=True)

    def when(x):
        def d(v):
            if v == "Present":
                return T["present"]
            m, _, y = v.partition(" ")
            return f"{T['months'].get(m, m)} {y}".strip()
        return f"{d(x['start'])} {T['to']} {d(x['end'])}"

    def ar_page(title, body, current, en_href):
        nav = [(T["nav"]["models"], "../models.html", "models"), (T["nav"]["about"], "about.html", "about"), (T["nav"]["cv"], "../cv/financial-modeler/cv.pdf", "cv")]
        links = "".join(f'<a href="{h}"{" aria-current=page" if k == current else ""}>{e(l)}</a>' for l, h, k in nav)
        return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(T['lede'])}">
<link rel="alternate" hreflang="en" href="../{en_href}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600&family=Inter:wght@400;600&family=Space+Grotesk:wght@500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../assets/site.css">
<style>body,h1,h2,h3,.brand,.band b,.steps b,.q{{font-family:"IBM Plex Sans Arabic",Inter,sans-serif}}h1{{line-height:1.25}}h2,h3{{line-height:1.3}}.cred{{border-left:0;border-right:3px solid var(--green);padding:6px 14px 6px 0}}svg{{direction:ltr}}@media(min-width:901px){{.steps div:first-child{{border-radius:0 14px 14px 0}}.steps div:last-child{{border-radius:14px 0 0 14px}}}}</style></head><body>
<header class="top"><div class="w"><a class="brand" href="index.html">{e(T['name'])}<b>.</b></a><nav>{links}<a href="../{en_href}" lang="en">{e(T['nav']['switch'])}</a></nav></div></header>
<main>{body}</main>
<footer><div class="w"><div><div class="brand" style="font-size:26px">{e(T['name'])}<b>.</b></div><small>{e(T['footer_role'])}</small></div>
<div><p dir="ltr">{e(p['email'])}<br>{e(p['phone'])}</p><p><a href="{e(p['linkedin'])}" dir="ltr">{e(p['linkedin_label'])}</a></p></div></div></footer>
</body></html>"""

    jobs = "".join(f"""<div class="job">{logo(x, '../')}<div><h3>{e(T['roles'].get(x['role'], x['role']))}</h3><div class="meta">{e(x['company'])} · {e(T['locations'].get(x['location'], x['location']))}</div></div>
<div class="meta when">{e(when(x))}</div></div>""" for x in exp)
    credhtml = "".join(f"""<div class="cred"><b dir="ltr">{e(c['name'])}</b><div class="meta">{e(c['issuer'])}</div>{f'<a href="{e(c["url"])}">{e(T["verify"])}</a>' if c.get('url') else ''}</div>""" for c in creds)
    cards = "".join(f"""<a class="card" href="../models/{c['slug']}.html"><div class="chips"><span class="chip">{e(T['cases'][c['slug']]['sector'])}</span></div>
<h3>{e(T['cases'][c['slug']]['name'])}</h3><p>{e(T['cases'][c['slug']]['question'])}</p><div class="meta">{e(T['in_english'])}</div></a>""" for c in cases if c['slug'] in T['cases'])
    hero = cases[0]
    band = "".join(f"<div><b>{e(a)}</b><span>{e(b)}</span></div>" for a, b in T["band"])
    steps = "".join(f"<div><b>{e(a)}</b><p>{e(b)}</p></div>" for a, b in T["review_steps"])
    body = f"""<div class="w hero"><div><h1>{e(T['headline'])}</h1><p class="lede">{e(T['lede'])}</p>
<div class="row"><a class="btn" href="../models.html">{e(T['see_models'])}</a><a class="btn alt" href="../cv/financial-modeler/cv.pdf">{e(T['download_cv'])}</a></div></div>
<div class="fig"><h3>{e(T['chart_title'])}</h3><p class="note">{e(T['chart_note'])}</p>{chart(hero, hero['headline_chart'], 330)}</div></div>
<div class="band"><div class="w">{band}</div></div>
<section><div class="w"><h2>{e(T['case_studies'])}</h2><div class="cards">{cards}</div><p class="meta" style="margin-top:16px"><a href="../models.html">{e(T['all_models'])} ({total})</a></p></div></section>
<section style="padding-top:0"><div class="w"><h2>{e(T['review_title'])}</h2><div class="steps">{steps}</div></div></section>
<section style="padding-top:0"><div class="w two"><div><h2>{e(T['experience'])}</h2><div class="jobs">{jobs}</div></div><div><h2>{e(T['credentials'])}</h2><div class="creds">{credhtml}</div></div></div></section>"""
    (OUT / "ar/index.html").write_text(ar_page(f"{T['name']}، مُنمذج مالي", body, "", "index.html"), encoding="utf-8")
    photo = '<img src="../assets/tarig.jpg" alt="" style="width:100%;border-radius:18px;aspect-ratio:4/5;object-fit:cover">'
    body = f"""<section><div class="w hero" style="padding:0"><div><h1>{e(T['about_title'])}</h1><p class="lede">{e(T['summary'])}</p>
<div class="row"><a class="btn" href="../cv/financial-modeler/cv.pdf">{e(T['download_cv'])}</a><a class="btn alt" href="{e(p['linkedin'])}">{e(T['linkedin'])}</a></div></div><div>{photo}</div></div></section>
<section style="padding-top:0"><div class="w"><h2>{e(T['experience'])}</h2><div class="jobs">{jobs}</div></div></section>
<section style="padding-top:0"><div class="w"><h2>{e(T['credentials'])}</h2><div class="creds">{credhtml}</div></div></section>"""
    (OUT / "ar/about.html").write_text(ar_page(f"{T['about_title']} · {T['name']}", body, "about", "about.html"), encoding="utf-8")


if __name__ == "__main__":
    build()

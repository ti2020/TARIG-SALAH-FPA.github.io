#!/usr/bin/env python3
"""Build the CV, one-page resume and LinkedIn text from data/profile.json.

Usage:
    python3 tools/build.py              # every target role
    python3 tools/build.py fpa          # one target role
    python3 tools/build.py --no-pdf     # HTML and text only

Outputs go to cv/<target>/: cv.html, resume.html, linkedin.md, and cv.pdf /
resume.pdf when Google Chrome or Chromium is installed.
"""
import html
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "cv"

e = html.escape


def load():
    profile = json.loads((ROOT / "data" / "profile.json").read_text(encoding="utf-8"))
    models_path = ROOT / profile["portfolio"]["models_file"]
    models = json.loads(models_path.read_text(encoding="utf-8")) if models_path.exists() else []
    return profile, models


def visible(items):
    return [i for i in items if not i.get("hidden")]


def warn_hidden(profile):
    for x in profile["experience"]:
        if x.get("hidden"):
            print(f"  note: experience '{x['company']}' is hidden until filled in")
    for c in profile["certifications"]:
        if c.get("hidden"):
            print(f"  note: certification '{c['name']}' is hidden")


CSS = """
@page { size: A4; margin: 14mm 15mm; }
* { box-sizing: border-box; }
body { font-family: 'Segoe UI', Calibri, Arial, sans-serif; color: #1d2433; font-size: 10.3pt; line-height: 1.42; margin: 0; }
.page { max-width: 190mm; margin: 0 auto; padding: 8mm 0; }
header { border-bottom: 2.5px solid #0b2e59; padding-bottom: 8px; margin-bottom: 10px; }
h1 { font-size: 21pt; letter-spacing: .5px; margin: 0; color: #0b2e59; }
.title { font-size: 11.5pt; color: #b8860b; font-weight: 600; margin: 2px 0 5px; }
.contact { font-size: 9.2pt; color: #444; }
.contact a { color: #0b2e59; text-decoration: none; }
h2 { font-size: 10.5pt; text-transform: uppercase; letter-spacing: 1.2px; color: #0b2e59; border-bottom: 1px solid #c9d3e0; padding-bottom: 2px; margin: 13px 0 6px; }
.job { margin-bottom: 8px; page-break-inside: avoid; }
.job-head { display: flex; justify-content: space-between; align-items: baseline; }
.job-head .who { font-weight: 700; }
.job-head .when { font-size: 9.2pt; color: #555; white-space: nowrap; }
.job .where { font-size: 9.2pt; color: #555; }
ul { margin: 3px 0 0 16px; padding: 0; }
li { margin-bottom: 2px; }
.cert { margin: 1px 0; }
.cert a { color: #0b2e59; font-size: 9pt; }
.skills div { margin: 2px 0; }
.portfolio-box { background: #f3f6fa; border-left: 3px solid #b8860b; padding: 6px 10px; margin-top: 4px; }
.portfolio-box a { color: #0b2e59; font-weight: 600; }
@media print { .page { padding: 0; } a { color: inherit; } }
"""


def header_html(p, target):
    c = p["person"]
    return f"""<header>
<h1>{e(c['name_display'])}</h1>
<div class="title">{e(target['title'])} | {e(c['credentials_line'])}</div>
<div class="contact">{e(c['location'])} · <a href="tel:{e(c['phone'].replace(' ', ''))}">{e(c['phone'])}</a> · <a href="{e(c.get('whatsapp', ''))}">WhatsApp</a>{f' · <a href="https://t.me/{e(c["telegram"])}">Telegram @{e(c["telegram"])}</a>' if c.get('telegram') else ''} · <a href="mailto:{e(c['email'])}">{e(c['email'])}</a> ·
<a href="{e(c['linkedin'])}">{e(c['linkedin_label'])}</a> · Portfolio: <a href="{e(c['portfolio'])}">{e(c['portfolio_label'])}</a></div>
</header>"""


def jobs_html(p, resume=False):
    out = []
    for x in visible(p["experience"]):
        bullets = x["bullets"]
        if resume and "resume_bullets" in x:
            bullets = [bullets[i] for i in x["resume_bullets"]]
        lis = "".join(f"<li>{e(b)}</li>" for b in bullets)
        out.append(f"""<div class="job"><div class="job-head"><span class="who">{e(x['role'])}, {e(x['company'])}</span>
<span class="when">{e(x['start'])} – {e(x['end'])}</span></div><div class="where">{e(x['location'])}</div><ul>{lis}</ul></div>""")
    return "\n".join(out)


def certs_html(p, resume=False):
    """Professional certifications first, then job simulations and courses
    (items with a "kind"). Every item with a "url" gets a Verify link."""
    certs = visible(p["certifications"])
    main = [c for c in certs if not c.get("kind")]
    minor = [c for c in certs if c.get("kind")]

    def verify(c, label="Verify"):
        return f' <a href="{e(c["url"])}">{label}</a>' if c.get("url") else ""

    if resume:
        top = " · ".join(f"<b>{e(c['name'])}</b> ({e(c['issuer'])}){verify(c)}"
                         for c in main if c.get("featured"))
        also = ", ".join(
            (f'<a href="{e(c["url"])}">{e(c["name"])}</a>' if c.get("url") else e(c["name"]))
            for c in main if not c.get("featured"))
        return (f"<div class='cert'>{top}</div>"
                f"<div class='cert' style='font-size:9pt;color:#555'>Also (click to verify): {also}</div>")
    rows = []
    for c in main:
        status = f" ({e(c['status'])})" if c.get("status") else ""
        extra = f' · <a href="{e(c["extra_url"])}">{e(c["extra_label"])}</a>' if c.get("extra_url") else ""
        rows.append(f'<div class="cert"><b>{e(c["name"])}</b>{status}, {e(c["issuer"])} ·{verify(c)}{extra}</div>')
    if minor:
        items = ", ".join(
            (f'<a href="{e(c["url"])}">{e(c.get("short", c["name"]))}</a>' if c.get("url")
             else e(c.get("short", c["name"]))) for c in minor)
        rows.append(f'<div class="cert" style="margin-top:4px;font-size:9.4pt"><b>Job simulations &amp; courses</b> '
                    f'(click to verify): {items}</div>')
    return "\n".join(rows)


def skills_html(p, target):
    rows = []
    for key in target["skills_first"]:
        s = p["skills"][key]
        rows.append(f"<div><b>{e(s['label'])}:</b> {e(', '.join(s['items']))}</div>")
    return '<div class="skills">' + "".join(rows) + "</div>"


def education_html(p):
    return "".join(
        f"<div class='job-head'><span><b>{e(x['degree'])}</b>, {e(x['school'])}</span><span class='when'>{e(x['start'])} – {e(x['end'])}</span></div>"
        for x in p["education"])


def portfolio_html(p, models, show=6):
    c = p["person"]
    names = ", ".join(m["name"].title() for m in models[:show])
    more = f" and {len(models) - show} more" if len(models) > show else ""
    return f"""<div class="portfolio-box">{e(p['portfolio']['blurb'])}, including {e(names)}{e(more)}.
<a href="{e(c['portfolio'])}">View the portfolio</a></div>"""


COMPACT_CSS = """
@page { margin: 11mm 13mm; }
body { font-size: 9.6pt; line-height: 1.35; }
h2 { margin: 9px 0 4px; }
.job { margin-bottom: 5px; }
li { margin-bottom: 1px; }
.page { padding: 2mm 0; }
"""


def page(title, body, compact=False):
    css = CSS + (COMPACT_CSS if compact else "")
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{e(title)}</title>
<meta name="viewport" content="width=device-width, initial-scale=1"><style>{css}</style></head>
<body><div class="page">{body}</div></body></html>"""


def build_cv(p, models, target):
    body = (header_html(p, target)
            + f"<h2>Professional Summary</h2><p>{e(target['summary'])}</p>"
            + f"<h2>Financial Modeling Portfolio</h2>{portfolio_html(p, models)}"
            + f"<h2>Experience</h2>{jobs_html(p)}"
            + f"<h2>Certifications</h2>{certs_html(p)}"
            + f"<h2>Skills</h2>{skills_html(p, target)}"
            + f"<h2>Education</h2>{education_html(p)}"
            + "<h2>Awards & Recognition</h2><ul>" + "".join(f"<li>{e(a)}</li>" for a in p["awards"]) + "</ul>")
    return page(f"{p['person']['name']} | CV | {target['title']}", body)


def build_resume(p, models, target):
    body = (header_html(p, target)
            + f"<h2>Summary</h2><p>{e(target['summary'])}</p>"
            + portfolio_html(p, models, show=3)
            + f"<h2>Experience</h2>{jobs_html(p, resume=True)}"
            + f"<h2>Certifications</h2>{certs_html(p, resume=True)}"
            + f"<h2>Skills</h2>{skills_html(p, target)}"
            + f"<h2>Education</h2>{education_html(p)}")
    return page(f"{p['person']['name']} | Resume | {target['title']}", body, compact=True)


def build_linkedin(p, models, target):
    c = p["person"]
    certs = visible(p["certifications"])
    featured = " | ".join(x["name"].split("(")[-1].rstrip(")") for x in certs if x.get("featured"))
    lines = [
        f"# LinkedIn text: {target['title']}",
        "",
        "Copy each block into the matching LinkedIn field.",
        "",
        "## Headline (max 220 characters)",
        "",
        f"{target['title']} | {featured} | IFRS · FP&A · Valuation | Portfolio of {len(models)} FMI-standard models",
        "",
        "## About",
        "",
        target["summary"],
        "",
        f"Portfolio: {c['portfolio']}",
        "",
        "Credentials: " + ", ".join(f"{x['name']} ({x['issuer']})" for x in certs if not x.get("kind")) + ".",
        "",
        "## Experience entries",
        "",
    ]
    for x in visible(p["experience"]):
        lines += [f"### {x['role']}, {x['company']} ({x['start']} – {x['end']})", ""]
        lines += [f"• {b}" for b in x["bullets"]]
        lines.append("")
    lines += ["## Skills to pin (top 3)", ""]
    for key in target["skills_first"]:
        lines.append(f"- {p['skills'][key]['items'][0]}")
    lines += ["", "## Featured section", "",
              f"- Portfolio website: {c['portfolio']}"]
    lines += [f"- {x['name']}: {x['url']}" for x in certs if x.get("featured") and x.get("url")]
    lines += ["", "## Verification links (every certificate)", ""]
    lines += [f"- {x['name']} ({x['issuer']}): {x['url']}" for x in certs if x.get("url")]
    text = "\n".join(lines) + "\n"
    headline = lines[6]
    if len(headline) > 220:
        print(f"  warning: headline is {len(headline)} characters, LinkedIn allows 220")
    if len(target["summary"]) > 2600:
        print("  warning: About text is over LinkedIn's 2,600 character limit")
    return text


def find_chrome():
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome"):
        path = shutil.which(name)
        if path:
            return path
    return None


def to_pdf(chrome, src, dst):
    subprocess.run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={dst}", src.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)


def main(argv):
    pdf = "--no-pdf" not in argv
    wanted = [a for a in argv if not a.startswith("--")]
    p, models = load()
    warn_hidden(p)
    targets = wanted or list(p["targets"])
    chrome = find_chrome() if pdf else None
    if pdf and not chrome:
        print("  note: Chrome/Chromium not found, skipping PDFs (open the HTML and print to PDF instead)")
    for key in targets:
        if key not in p["targets"]:
            sys.exit(f"Unknown target '{key}'. Options: {', '.join(p['targets'])}")
        t = p["targets"][key]
        d = OUT / key
        d.mkdir(parents=True, exist_ok=True)
        (d / "cv.html").write_text(build_cv(p, models, t), encoding="utf-8")
        (d / "resume.html").write_text(build_resume(p, models, t), encoding="utf-8")
        (d / "linkedin.md").write_text(build_linkedin(p, models, t), encoding="utf-8")
        if chrome:
            to_pdf(chrome, d / "cv.html", d / "cv.pdf")
            to_pdf(chrome, d / "resume.html", d / "resume.pdf")
        print(f"built {key}")
    if p["default_target"] in targets and chrome:
        shutil.copy(OUT / p["default_target"] / "cv.pdf", OUT / "Tarig_Salah_CV.pdf")
        shutil.copy(OUT / p["default_target"] / "resume.pdf", OUT / "Tarig_Salah_Resume.pdf")


if __name__ == "__main__":
    main(sys.argv[1:])

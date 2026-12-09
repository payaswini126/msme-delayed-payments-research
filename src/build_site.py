"""Pre-render the static showcase in site/ from outputs/findings.json and report/REPORT.md.

No build step runs on Vercel: this script is run locally and its output (site/) is committed.
"""
from __future__ import annotations

import json
import shutil
from datetime import date
from pathlib import Path
from string import Template

import markdown

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
URL = "https://msme-delayed-payments-research.vercel.app"
REPO = "https://github.com/payaswini126/msme-delayed-payments-research"
PORTFOLIO = "https://payaswini-portfolio-seven.vercel.app/"
FONTS = "https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@500;700&family=Space+Grotesk:wght@400;500;600;700&display=swap"
TITLE = "Paid Late, Paid Less: MSME Delayed Payments Research"
DESC = ("Research report on India's MSME delayed payments: 2.57 lakh claims worth Rs 55,244 crore, Rs 20,029 crore "
        "still stuck and 56 paise recovered per rupee.")
REPORT_TITLE = "Full Report: Delayed Payments to India's Micro & Small Suppliers"
REPORT_DESC = ("Methodology, data, findings, limitations and 7 recommendations from the MSME Samadhaan delayed-payment "
               "data (snapshot 9 Dec 2026).")


def inr(x: float) -> str:
    """Indian digit grouping: 256892 -> 2,56,892."""
    s = f"{int(round(x))}"
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts + [tail])


def head(title: str, desc: str, path: str, kind: str, extra: str = "", robots: str = "index, follow, max-image-preview:large") -> str:
    url = URL + path
    person = {"@type": "Person", "name": "Payaswini N", "url": PORTFOLIO, "sameAs": ["https://github.com/payaswini126"]}
    graph = [{"@type": "WebSite", "@id": URL + "/#website", "name": "Paid Late, Paid Less", "url": URL + "/", "inLanguage": "en", "author": person},
             {"@type": kind, "name": title, "headline": title, "url": url, "description": desc, "inLanguage": "en",
              "genre": "Researcher report", "datePublished": "2026-12-09",
              "keywords": "MSME delayed payments, MSME Samadhaan, MSEFC, TReDS, Section 43B(h), India, research report",
              "image": URL + "/og-image.png", "sameAs": [REPO], "author": person, "publisher": person,
              "isBasedOn": "https://samadhaan.msme.gov.in/MyMsme/MSEFC/MSEFC_Welcome.aspx"}]
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    alt = "Paid Late, Paid Less: research on delayed payments to India's micro and small suppliers"
    return f"""<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<!-- seo:start -->
<title>{title}</title>
<meta name="description" content="{desc}" />
<link rel="canonical" href="{url}" />
<meta name="robots" content="{robots}" />
<meta name="author" content="Payaswini N" />
<meta name="theme-color" content="#F6F5F1" />
<link rel="icon" href="/favicon.svg" type="image/svg+xml" />
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png" />
<link rel="apple-touch-icon" href="/apple-touch-icon.png" />
<meta property="og:type" content="article" />
<meta property="og:site_name" content="Paid Late, Paid Less" />
<meta property="og:locale" content="en_IN" />
<meta property="og:title" content="{title}" />
<meta property="og:description" content="{desc}" />
<meta property="og:url" content="{url}" />
<meta property="og:image" content="{URL}/og-image.png" />
<meta property="og:image:width" content="1200" />
<meta property="og:image:height" content="630" />
<meta property="og:image:alt" content="{alt}" />
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="{title}" />
<meta name="twitter:description" content="{desc}" />
<meta name="twitter:image" content="{URL}/og-image.png" />
<meta name="twitter:image:alt" content="{alt}" />
<script type="application/ld+json">{ld}</script>
<!-- seo:end -->
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link rel="preload" as="style" href="{FONTS}" />
<link href="{FONTS}" rel="stylesheet" />
<link rel="stylesheet" href="/assets/style.css" />
<script>document.documentElement.classList.add('js')</script>
{extra}"""


CCOL = {"Backlogged": "var(--coral)", "Steady deciders": "var(--mint)", "High recovery": "var(--sky)"}

NAV = """<a class="skip" href="#main">Skip to content</a>
<nav class="nav" id="nav" aria-label="Main">
  <a class="brand" href="/"><span>R-007</span>Paid Late</a>
  <a class="l" href="/#findings">Findings</a><a class="l" href="/#states">States</a><a class="l" href="/#method">Method</a><a class="l" href="/#recs">Fixes</a>
  <a class="cta" href="/report/">Full report</a>
</nav>"""

FOOT = f"""<footer><div class="wrap row">
  <p style="margin:0">Research by <a href="{PORTFOLIO}">Payaswini N</a> · Data: Ministry of MSME, <a href="https://samadhaan.msme.gov.in/MyMsme/MSEFC/MSEFC_Welcome.aspx">MSME Samadhaan</a> (public, snapshot 9 Dec 2026)</p>
  <p class="mono" style="margin:0"><a href="{REPO}">Source on GitHub</a> · <a href="/report/">Full report</a> · Problem via <a href="https://razorpay.com/m/fix-my-itch/">Razorpay Fix My Itch</a></p>
</div></footer>"""

SCRIPTS = """<script src="https://cdn.jsdelivr.net/npm/lenis@1.1.13/dist/lenis.min.js" defer></script>
<script src="https://cdn.jsdelivr.net/npm/motion@11.11.13/dist/motion.js" defer></script>
<script src="/assets/app.js" defer></script>"""


def index(f: dict) -> str:
    n = f["national"]
    bt = f["buyer_types"]
    g, p = bt["Government / PSU"], bt["Private / other"]
    cp = f["cluster_profile"]
    ka = f["karnataka"]
    funnel_colors = ["var(--coral)", "var(--mint)", "var(--lilac)", "var(--yellow)", "var(--pink)"]
    maxcr = max(x["cr"] for x in f["funnel"])
    frows = "\n".join(
        f'<div class="frow"><span class="lab">{x["stage"]}</span><span class="bar" role="img" aria-label="{x["stage"]}: Rs {inr(x["cr"])} crore, {inr(x["n"])} applications"><i style="--w:{x["cr"]/maxcr:.3f};background:{c}" data-cr="{x["cr"]/maxcr:.3f}" data-n="{x["n"]/max(y["n"] for y in f["funnel"]):.3f}"></i></span>'
        f'<span class="val" data-cr="₹{inr(x["cr"])} cr" data-n="{inr(x["n"])} apps">₹{inr(x["cr"])} cr</span></div>'
        for x, c in zip(f["funnel"], funnel_colors))
    cats = [c for c in f["categories"] if c["recovery_pct"] is not None]
    cats.sort(key=lambda c: -c["recovery_pct"])
    crow = "\n".join(
        f'<div class="cat"><span>{c["category"]}</span><span class="bar" role="img" aria-label="{c["category"]}: {c["recovery_pct"]:.0f} percent recovered"><i class="{"g" if c["type"].startswith("Gov") else "p"}" style="--w:{min(c["recovery_pct"],100)/100:.3f}"></i></span><b>{c["recovery_pct"]:.0f}%</b></div>'
        for c in cats)
    srows = "\n".join(
        f'<div class="srow" data-cluster="{s["cluster"]}" style="--c:{CCOL.get(s["cluster"], "var(--yellow)")}"><span class="name">{s["state"]}</span><span class="bar" role="img" aria-label="{s["state"]}: Rs {inr(s["pending_cr"])} crore pending"><i style="--w:{s["pending_cr"]/f["states"][0]["pending_cr"]:.3f};background:var(--c)"></i></span><span class="num">₹{inr(s["pending_cr"])} cr · {s["pending_share_pct"]:.0f}%</span></div>'
        for s in f["states"] if s["filed_n"] >= 1000)
    t = Template(Path(ROOT / "src/index.template.html").read_text())
    return t.substitute(
        head=head(TITLE, DESC, "/", "CreativeWork"), nav=NAV, foot=FOOT, scripts=SCRIPTS,
        filed=inr(n["applications_filed"]), claimed=inr(n["amount_claimed_cr"]), pending_cr=inr(n["pending_cr"]),
        pending_n=inr(n["pending_n"]), paise=int(n["recovery_paise_per_rupee"]), never_n=inr(n["never_viewed_n"]),
        never_cr=inr(n["never_viewed_cr"]), interest=inr(n["statutory_interest_on_pending_cr_per_year"]),
        stat_rate=n["statutory_rate_pct"], eff_rate=n["statutory_effective_annual_pct"], bank=n["bank_rate_pct"],
        avg_claim=n["avg_claim_lakh"], rejected_pct=n["rejected_pct"], ls_n=inr(n["lok_sabha_jul2026_pending_n"]),
        ls_cr=inr(n["lok_sabha_jul2026_pending_cr"]), chg=abs(n["pending_change_since_jul_pct_n"]),
        disposed_claim=inr(n["disposed_claim_cr"]), disposed_settled=inr(n["disposed_settled_cr"]),
        g_avg=g["avg_claim_lakh"], g_rec=g["recovery_pct"], g_rej=g["rejected_pct"], g_share=g["share_of_claims_pct"], g_n=inr(g["filed_n"]),
        p_avg=p["avg_claim_lakh"], p_rec=p["recovery_pct"], p_rej=p["rejected_pct"], p_share=p["share_of_claims_pct"], p_n=inr(p["filed_n"]),
        funnel=frows, cats=crow, states=srows,
        calc0=inr(500000 * ((1 + 3 * n["bank_rate_pct"] / 100 / 12) ** (180 / 30.4375) - 1)),
        top5=f["top5_states_pending_share_pct"], b_pend=cp["Backlogged"]["pending_share_pct"], b_dec=cp["Backlogged"]["decided_pct"],
        b_never=cp["Backlogged"]["never_viewed_pct"], s_rec=cp["Steady deciders"]["recovery_pct"], s_dec=cp["Steady deciders"]["decided_pct"],
        h_rec=cp["High recovery"]["recovery_pct"], h_pend=cp["High recovery"]["pending_share_pct"],
        ka_cr=inr(ka["filed_cr"]), ka_pend=ka["pending_share_pct"], ka_rec=round(ka["recovery_pct"]),
        rho=f["spearman_volume_vs_pending_share"], treds_n=f["treds"]["cpses"], treds_2019=f["treds"]["onboarded_by_2019_pct"],
        treds_new=f["treds"]["onboarded_2025_or_later"], cpse_top2=f["cpse_top2_ministry_share_pct"], url=URL, repo=REPO)


def report_page() -> str:
    md = (ROOT / "report/REPORT.md").read_text().replace("](charts/", "](/charts/")
    body = markdown.markdown(md, extensions=["tables", "sane_lists"])
    body = body.replace("<img ", '<img loading="lazy" width="1350" height="660" ')
    body = body.replace("<h1>", '<p class="eyebrow mono"><span>Research report · R-007</span></p><h1>', 1)
    return f"""<!doctype html>
<html lang="en"><head>
{head(REPORT_TITLE, REPORT_DESC, "/report/", "CreativeWork")}
</head><body>
{NAV}
<main id="main" class="doc">
{body}
<p><a class="btn dark" href="/">← Back to the visual summary</a> <a class="btn" href="{REPO}">Code &amp; data on GitHub</a></p>
</main>
{FOOT}
{SCRIPTS}
</body></html>
"""


def page404() -> str:
    return f"""<!doctype html>
<html lang="en"><head>
{head("Page not found · Paid Late, Paid Less", "This page does not exist. Go back to the MSME delayed payments research report.", "/404", "WebPage", robots="noindex, follow")}
</head><body>
{NAV}
<main id="main" class="doc" style="text-align:center">
<p class="eyebrow mono"><span>Error 404</span></p>
<h1>This invoice went <em class="serif">missing.</em></h1>
<p class="intro" style="margin:0 auto 26px">The page you asked for is not here. Unlike a delayed payment, you can get back right away.</p>
<p><a class="btn dark" href="/">Back to the report</a></p>
</main>
{FOOT}
</body></html>
"""


def main() -> None:
    f = json.loads((ROOT / "outputs/findings.json").read_text())
    (SITE / "index.html").write_text(index(f))
    (SITE / "report").mkdir(exist_ok=True)
    (SITE / "report/index.html").write_text(report_page())
    (SITE / "404.html").write_text(page404())
    (SITE / "charts").mkdir(exist_ok=True)
    for png in (ROOT / "report/charts").glob("*.png"):
        shutil.copy(png, SITE / "charts" / png.name)
    today = date(2026, 12, 9).isoformat()
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {URL}/sitemap.xml\n")
    (SITE / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f'  <url><loc>{URL}/</loc><lastmod>{today}</lastmod><changefreq>monthly</changefreq><priority>1.0</priority></url>\n'
        f'  <url><loc>{URL}/report/</loc><lastmod>{today}</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>\n'
        "</urlset>\n")
    print("site built:", ", ".join(sorted(p.name for p in SITE.iterdir())))


if __name__ == "__main__":
    main()

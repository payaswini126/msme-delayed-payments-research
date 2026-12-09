# Paid Late, Paid Less: Delayed Payments to India's Micro & Small Suppliers

**Role: Researcher** · A research report with real government data, a reproducible Python + SQL analysis, and an interactive static showcase.

![Showcase hero](docs/screenshots/desktop-hero.png)

## Live demo
**https://msme-delayed-payments-research.vercel.app** (a static site in `site/`, meant to be imported on Vercel; the URL works once the repo is imported).
Full report page: `/report/` · Report source: [`report/REPORT.md`](report/REPORT.md)

## 1. Problem
Razorpay's **Fix My Itch** (B2B Services) lists *"Why can't SMEs negotiate favorable payment terms with large buyers?"* with an **Itch Score of 82.8**, the highest of its sample problems ([source](https://razorpay.com/m/fix-my-itch/)).

Indian law already protects micro and small enterprises (MSEs): buyers must pay within **45 days** (MSMED Act s.15), late payment costs **3× the RBI Bank Rate compounded monthly** (s.16), and state councils (MSEFCs) must decide disputes within **90 days**. So why do suppliers still accept bad terms? This project uses the government's own delayed-payment data to measure how well that protection actually works.

## 2. Why it matters
- **₹55,244 crore** has been claimed in **2,56,892** delayed-payment applications since 2017.
- **₹20,029 crore** (84,550 applications and cases) is **still unresolved**, and at today's statutory rate that money builds up about **₹4,096 crore a year** in interest owed to suppliers.
- A small supplier that complains risks losing its buyer. If enforcement is slow and uncertain, the law gives it no real bargaining power.

## 3. Key findings
| # | Finding |
|---|---|
| 1 | Councils awarded **56 paise per ₹1 claimed** in decided cases (₹9,314 cr of ₹16,616 cr). Only about 17% of all money claimed has come back through the system. |
| 2 | **32,962 applications (₹5,418 cr) have never been opened by any council, and all of them are over a year old.** The law allows 90 days. |
| 3 | Pendency fell only **6.8%** since Parliament was told 90,756 cases / ₹21,030 cr on 30 Jul 2026. |
| 4 | **Government and PSU buyers** account for 13% of applications but **34% of the money**. Their average claim is **₹57.7 lakh** (vs ₹16.2 lakh for private buyers), yet suppliers recover **49%** from them (vs 60%). Central Ministries: **30%**. |
| 5 | **5 states hold 58% of the stuck money.** KMeans finds 7 **"Backlogged"** states (76% of claimed money pending, 6.5% decided). Karnataka has only 3.9% pending and 94% recovery. Busier states are not more backlogged (Spearman ρ = −0.30). |
| 6 | 68% of 200 CPSEs joined **TReDS** by 2019, yet delays continue. Registering on TReDS is not the same as paying through it. |

![Claims funnel](report/charts/01_claims_funnel.png)
![Recovery by buyer type](report/charts/03_recovery_by_buyer.png)
![States](report/charts/02_states_pending.png)

## 4. Approach (methodology)
1. **Collect:** `src/fetch_samadhaan.py` downloads 8 public report pages from [MSME Samadhaan](https://samadhaan.msme.gov.in/MyMsme/MSEFC/MSEFC_Welcome.aspx) (Ministry of MSME; no login, no key). The 9 Dec 2026 snapshot is committed in `data/raw/html/` with SHA-256 hashes in `data/raw/manifest.json`.
2. **Parse & validate:** `src/parse_samadhaan.py` splits Samadhaan's combined "count amount" cells into tidy CSVs (`data/clean/`), stops on any mismatch, and checks state rows against the national totals.
3. **Analyse:** `src/analyze.py` uses Pandas for recovery, pending and decided shares, scikit-learn **KMeans (k = 3, standardised, 50 restarts)** to cluster the 21 states with 1,000+ filings, a Spearman correlation, and statutory interest at 3 × 6.25% Bank Rate. It also draws the Matplotlib charts.
4. **Cross-check in SQL:** `sql/schema_mysql.sql` (MySQL 8) plus 6 analytical queries in `sql/queries.sql` (window functions, `NULLIF`, `RANK`), run on **DuckDB** by `src/run_sql.py`, which writes [`outputs/sql_results.md`](outputs/sql_results.md) and a SQLite copy for BI tools.
5. **Triangulate:** the numbers were checked against Lok Sabha USQ 3028 (6 Aug 2026), the TReDS gazette notification, CBDT Circular 1/2024 (s.43B(h)) and the RBI policy of 4 Dec 2026.
6. **Publish:** `src/build_site.py` pre-renders the static showcase (`site/`) and the HTML report from the same `findings.json`, so every number on the site comes from the analysis.

**Limitations** (see report §6): only filed disputes appear (so the totals are a lower bound), the data is a single snapshot with no case dates, awards may include interest and are not the same as cash received, rejection reasons are not published, and filings on the ODR portal (since 15 Oct 2025) are not visible.

**Data honesty:** all data is **real public data**. **No synthetic data is used.** The site's interest calculator only applies the s.16 formula to numbers the visitor types in.

## 5. Recommendations (summary)
R1 put the 45-day clock on the e-invoice · R2 publish buyer payment-days scores · R3 service levels for each state council, clearing the 1 yr+ backlog first · R4 escrow for government and PSU dues · R5 measure TReDS use, not sign-ups · R6 pre-checks at filing to cut the 32% rejection rate · R7 a receivables co-pilot product for MSEs. Details, owners and KPIs are in the [report](report/REPORT.md#7-recommendations).

## 6. Tech stack
Python 3 · Pandas · scikit-learn (KMeans, StandardScaler) · Matplotlib · Requests + lxml (scraping public HTML) · SQL (MySQL 8 schema) · DuckDB · SQLite · Markdown → HTML · HTML / CSS / JavaScript (Canvas, IntersectionObserver, View Transitions API) · Lenis · Motion · Vercel (static)

## 7. Project structure
```
data/raw/html/        public Samadhaan report pages (snapshot 2026-12-09) + manifest.json
data/clean/           tidy CSVs + headline.json
src/                  fetch → parse → analyze → run_sql → build_site
sql/                  MySQL 8 schema + analytical queries
outputs/              findings.json, state_metrics.csv, sql_results.md
report/REPORT.md      the research report (+ charts/)
site/                 static showcase served by Vercel (no build step)
```

## 8. How to run
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
./run_all.sh              # rebuild everything from the committed snapshot
./run_all.sh --refresh    # re-download the latest Samadhaan figures first
python3 -m http.server 8080 -d site   # preview the showcase at http://localhost:8080
```

## 9. Deploy (Vercel)
Import the repo with **Framework preset: Other**, Root directory empty, no build or install command overrides and no environment variables. `vercel.json` sets `framework: null`, empty build/install commands and `outputDirectory: "site"`, and serves `robots.txt` as `text/plain` and `sitemap.xml` as `application/xml`. `.vercelignore` keeps the Python code out of the deployment, so Vercel never detects a Python project.

## 10. Showcase design
Editorial magazine + huge serif headlines + playful colour (Refero style families): an interactive hero of "invoice" coins orbiting a backlog that you can stir and fling, monospace HUD labels, a "Scroll to continue" cue, fade/rise/blur appear-on-scroll, clip-path heading wipes, a frosted nav that shrinks on scroll, a marquee, a pill toggle with a sliding indicator, a state filter using View Transitions, a sticky section, count-up KPIs and pill-shaped bars that draw in. Fully responsive, WCAG-AA contrast, and respects `prefers-reduced-motion`.

| Funnel | States |
|---|---|
| ![Funnel](docs/screenshots/funnel.png) | ![States](docs/screenshots/states.png) |

<img src="docs/screenshots/mobile.png" alt="Mobile view" width="280" />

### Credits
- [Lenis](https://lenis.dev/) smooth scroll (MIT) and [Motion](https://motion.dev/) (MIT), both loaded from a CDN.
- Marquee and Number Ticker patterns from [Magic UI](https://magicui.design/) via [21st.dev](https://21st.dev/) (MIT), rewritten in plain JS/CSS and restyled to the candy palette.
- Fonts: Space Grotesk, Instrument Serif and JetBrains Mono (SIL Open Font License, Google Fonts).

## 11. Sources
1. Razorpay, *Fix My Itch*: https://razorpay.com/m/fix-my-itch/
2. Ministry of MSME, *MSME Samadhaan* public reports (accessed 9 Dec 2026): https://samadhaan.msme.gov.in/MyMsme/MSEFC/MSEFC_Welcome.aspx
3. Lok Sabha USQ 3028, *Pendency on MSME Samadhaan Portal*, 6 Aug 2026: https://sansad.in/getFile/lsapps/loksabhaquestions/annex/188/AU3028_5me0s9.pdf
4. MSMED Act 2006: https://www.indiacode.nic.in/handle/123456789/2013
5. S.O. 4845(E), 7 Nov 2024 (TReDS mandate): https://gazettetracker.com/g/CG-DL-E-07112024-258523
6. CBDT Circular 1/2024 (s.43B(h)): https://www.incometaxindia.gov.in/w/circular-no.-1/2024-circular-explaining-the-provisions-of-the-finance-act-2023
7. PIB, ODR portal launch (MSME Day 2025): https://www.pib.gov.in/PressReleseDetailm.aspx?PRID=2139800
8. RBI Monetary Policy Statement, 4 Dec 2026: https://www.rbi.org.in/SCRIPTs/BS_PressReleaseDisplay.aspx?prid=64116
9. LegalUp, MSME ODR portal filing guide (Nov 2026): https://legalup.in/insights/msme-odr-portal-delayed-payment-reference

Data is public information published by the Government of India and is reproduced here for research with attribution.

---
Built by **Payaswini N** · [Portfolio](https://payaswini-portfolio-seven.vercel.app/) · [GitHub](https://github.com/payaswini126)

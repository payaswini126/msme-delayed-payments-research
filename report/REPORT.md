# Paid Late, Paid Less: Delayed Payments to India's Micro & Small Suppliers

**A research report on the MSME Samadhaan delayed-payment data**  
Author: Payaswini N · Data snapshot: 9 December 2026 (IST) · Version 1.0

> Problem source: Razorpay **Fix My Itch**, B2B Services, *"Why can't SMEs negotiate favorable payment terms with large buyers?"* (Itch Score 82.8, the highest-scoring sample problem on the page): https://razorpay.com/m/fix-my-itch/

---

## 1. Executive summary

Indian law already caps payment terms to micro and small enterprises (MSEs) at **45 days** and charges late buyers **three times the RBI Bank Rate**, compounded monthly (MSMED Act 2006, s.15–16). This study asks why suppliers still cannot get paid on fair terms, using the government's own complaint data.

Five findings:

1. **Only about 1 rupee in 6 that suppliers claim comes back through the system.** MSEs have filed **2,56,892** delayed-payment applications worth **₹55,244 crore**. Councils decided cases covering ₹16,616 crore of claims and awarded **₹9,314 crore**, which is **56 paise for every rupee claimed** in a decided case and 17% of everything ever claimed.
2. **₹20,029 crore is still stuck.** 84,550 applications and cases (36% of all money claimed) are unresolved. That includes **32,962 applications (₹5,418 crore) that no council has even opened, every one of them over a year old**. Pendency fell only 6.8% (by count) since the 30 July 2026 figure given in Parliament (90,756 cases, ₹21,030 crore).
3. **The money owed piles up with interest.** At today's statutory rate (18.75% a year, 20.45% effective), the pending ₹20,029 crore builds up about **₹4,096 crore a year** in interest that suppliers are owed but cannot collect.
4. **Government buyers owe big tickets and pay back the least.** The average claim against a government or PSU buyer is **₹57.7 lakh**, against ₹16.2 lakh for private buyers. Yet decided cases against them return **49%** of the claim, against **60%** for private buyers. Central Ministries return just **30%**.
5. **The outcome depends on the state you are in.** Five states (UP, Delhi, Maharashtra, Gujarat, West Bengal) hold **58%** of pending money. A KMeans clustering of the 21 states with 1,000+ filings finds a **"Backlogged" group of 7 states** where 76% of claimed money is still pending and only 6.5% of applications were ever decided. **Karnataka** sits at the other end: only 3.9% of its ₹2,484 crore in claims is pending, and it recovers 94%.

**What this means:** small suppliers have little power to push for better terms, and it is not because no rule exists. Enforcing the rule is slow, uncertain and different in every state, so a supplier who complains risks losing the buyer for, on average, half the money a year or more later. The recommendations (section 7) focus on making enforcement automatic: putting the 45-day clock on invoices, publishing a buyer payment-days score, and setting service levels for each state council.

---

## 2. Research questions

| # | Question | Section |
|---|---|---|
| RQ1 | How big is the delayed-payment problem that reaches the formal system, and where does the money end up? | 5.1 |
| RQ2 | How much of a claim does a supplier actually get back, and how long does it take? | 5.1, 5.2 |
| RQ3 | Do government and PSU buyers behave differently from private buyers? | 5.3 |
| RQ4 | How much does the outcome depend on the state council? | 5.4 |
| RQ5 | Are the newer tools (TReDS, s.43B(h), the ODR portal) changing the picture? | 5.5 |

## 3. Background: the rules already on paper

| Mechanism | What it does | Source |
|---|---|---|
| MSMED Act 2006, s.15 | Buyer must pay an MSE supplier within the agreed period, **at most 45 days** after accepting the goods or services (15 days if there is no agreement) | MSMED Act; Samadhaan portal |
| MSMED Act, s.16 | Late payment costs **compound interest at 3× the RBI Bank Rate** with monthly rests | MSMED Act |
| MSMED Act, s.18–19 | State **MSE Facilitation Councils (MSEFCs)** settle disputes by conciliation or arbitration **within 90 days**. A buyer who appeals must first deposit 75% of the award | MSMED Act |
| MSME Samadhaan (2017) | Online filing and public monitoring of delayed-payment applications | Ministry of MSME |
| TReDS mandate (S.O. 4845(E), 7 Nov 2024) | Companies with turnover above ₹250 crore and all CPSEs must join TReDS invoice-discounting platforms by 31 Mar 2025 | Gazette of India |
| Income Tax s.43B(h) (from FY 2023-24) | A buyer cannot deduct a payment to an MSE as an expense until the year it is actually paid, if it is paid after the s.15 deadline | CBDT Circular 1/2024 |
| MSME ODR portal (launched 27 Jun 2025) | Online negotiation, conciliation and arbitration. Since 15 Oct 2025 all new applications are filed here, not on Samadhaan | PIB; Lok Sabha USQ 3028 |

## 4. Methodology

**Design.** A descriptive and comparative study of administrative data, using a point-in-time snapshot of every public report on the MSME Samadhaan portal, plus a review of documents on the policy tools above.

**Data collection.** `src/fetch_samadhaan.py` downloads 8 public report pages from `samadhaan.msme.gov.in` (no login, no API key). The raw HTML for 9 Dec 2026 is committed in `data/raw/html/`, with SHA-256 hashes in `data/raw/manifest.json`, so every number in this report can be checked again.

**Processing.** `src/parse_samadhaan.py` turns each report into tidy CSVs. Samadhaan prints a count and an amount in the same cell, and a decided cell holds three numbers (count, amount claimed, amount awarded). The parser splits every cell and stops with an error if the number of values is not what it expects.

| Clean table | Rows | Content |
|---|---|---|
| `state_summary.csv` | 36 states/UTs + total | filed, never viewed, in hearing, decided (claimed and awarded), age buckets |
| `buyer_category.csv` | 13 buyer types + total | rejected, mutually settled, decided, in hearing, never viewed |
| `cpse_by_ministry.csv` | 31 ministries + total | CPSE dues grouped by administrative ministry |
| `cpse_treds.csv` | 360 registrations (200 CPSEs) | TReDS platform and onboarding date |
| `headline.json` | 1 | national counters on the portal front page |

**Metrics.**
- *Recovery rate* = amount awarded ÷ amount claimed, in applications the council decided.
- *Pending share* = (never viewed + in hearing) amount ÷ amount filed.
- *Decided share* = decided applications ÷ applications filed.
- *Statutory interest* = pending amount × ((1 + 3 × 6.25% / 12)^12 − 1), using the RBI Bank Rate of 6.25% set on 4 Dec 2026.

**Analysis.** Pandas for the ratios. For states, scikit-learn **KMeans (k = 3, 50 restarts, standardised features)** on pending share, never-viewed share, recovery rate and decided share, run only on the 21 states with at least 1,000 filings so that small samples do not distort the groups. A Spearman correlation tests whether busier states have worse backlogs. The same results are rebuilt in SQL (`sql/queries.sql`, run on DuckDB and portable to MySQL 8) as a check.

**Validation.** State totals add up to the "Grand Total" row of each report (filed, ₹55,244.26 crore vs ₹55,244.29 crore in the buyer report, a rounding gap of ₹0.03 crore). The headline pendency matches the Lok Sabha answer of 6 Aug 2026 to within 7%, and the gap is explained by four months of disposals.

## 5. Findings

### 5.1 The claims funnel (RQ1, RQ2)

| Outcome | Applications | Share | ₹ crore | Share of ₹ |
|---|---:|---:|---:|---:|
| Rejected by council | 82,500 | 32.1% | 15,581 | 28.2% |
| Settled between the parties | 24,240 | 9.4% | 3,018 | 5.5% |
| Decided by council | 65,602 | 25.5% | 16,616 | 30.1% |
| Still in hearing | 51,588 | 20.1% | 14,612 | 26.4% |
| Never viewed (all 1 yr+) | 32,962 | 12.8% | 5,418 | 9.8% |
| **Total filed** | **2,56,892** | | **55,244** | |

![Claims funnel](charts/01_claims_funnel.png)

- The average claim is **₹21.5 lakh**, which is often months of revenue for a micro unit.
- In decided cases suppliers were awarded **₹9,314 crore of ₹16,616 crore claimed (56 paise per rupee)**. Awards can include s.16 interest, so the share of the *principal* recovered may be even lower.
- **Every single** application still waiting to be viewed is more than a year old (the age buckets from 0 to 365 days are all zero), even though the Act sets a 90-day limit for a decision.
- Nearly a third of applications are rejected, mostly for reasons the portal does not publish (see Limitations). That points to a gap in how suppliers are guided at filing.

### 5.2 Time is the hidden cost (RQ2)

The pending ₹20,029 crore is money suppliers have already earned. Under s.16 it should grow at 18.75% a year (20.45% effective), which is about **₹4,096 crore a year**. That interest only helps if it is ever collected. For a supplier, the realistic choice is between a 56-paise outcome a year or more from now and simply accepting the buyer's terms, so most never file. The 2.57 lakh applications are therefore likely to be a small fraction of all late payments (see Limitations).

### 5.3 Government vs private buyers (RQ3)

| Buyer type | Applications | Avg claim | Recovery in decided cases | Rejected |
|---|---:|---:|---:|---:|
| Government / PSU | 32,797 | ₹57.7 lakh | 49.2% | 26.6% |
| Private / other | 2,24,095 | ₹16.2 lakh | 60.3% | 32.9% |

![Recovery by buyer type](charts/03_recovery_by_buyer.png)

- Government and PSU buyers make up 13% of applications but **34% of the money** claimed (in ₹ terms).
- **Central Ministries (30%)**, **State PSUs (41%)** and **State Governments (47%)** have the lowest recovery. State PSUs also have the highest pending share (48.7%).
- Within CPSEs, the PSUs of two ministries, **Communications (25.2%) and Petroleum & Natural Gas (19.2%), account for 44% of all CPSE claims**. Heavy Industries PSUs return only **20%** in decided cases.

### 5.4 Your state decides your outcome (RQ4)

| Cluster (KMeans) | States | Pending share | Never-viewed share | Decided share | Recovery |
|---|---:|---:|---:|---:|---:|
| Backlogged | 7 | 75.8% | 56.4% | 6.5% | 81.9% |
| Steady deciders | 9 | 30.8% | 9.7% | 29.3% | 48.1% |
| High recovery | 5 | 26.6% | 10.7% | 19.5% | 91.1% |

![States](charts/02_states_pending.png)

- **Backlogged:** Uttar Pradesh, Andhra Pradesh, Madhya Pradesh, Jharkhand, Odisha, Uttarakhand, Himachal Pradesh. In Himachal Pradesh **92%** of applications have never been viewed. UP alone holds **₹3,185 crore** pending, the most of any state.
- **Steady deciders** (Delhi, Maharashtra, Gujarat, Tamil Nadu, Punjab, West Bengal, Telangana, Kerala, Assam) decide many cases but award less than half of what is claimed.
- **High recovery** (Karnataka, Haryana, Rajasthan, Chhattisgarh, Chandigarh) filter cases early and award close to the full claim to those that reach a decision. **Karnataka** has 13,900 applications, only 3.9% of the money still pending, and 94% recovery.
- Volume does not explain the backlog: Spearman ρ between filings and pending share is **−0.30**, so busier states actually tend to be *less* backlogged. Capacity and process matter more than demand.

### 5.5 Are the new tools working? (RQ5)

- **TReDS:** 200 CPSEs hold 360 platform registrations, but **68% joined by 2019**, and only 7 have joined since the 2025 deadline. Most of the CPSE group was already on TReDS before the mandate, so the 2024 notice mainly targets private companies above ₹250 crore, which this dataset does not cover. Being *registered* on TReDS is also not the same as actually *uploading invoices* there.
- **s.43B(h):** a tax penalty that applies only when the buyer's books show the delay. Its effect cannot be seen in Samadhaan data and needs MCA MSME Form-1 data (see Recommendations).
- **ODR portal:** since 15 Oct 2025 new applications go to the ODR portal, which publishes no public dashboard yet. The old Samadhaan backlog is shrinking slowly (−6.8% in four months).

## 6. Limitations

1. **Selection bias:** these are only disputes that suppliers chose to file. Most late payments never reach a council, so the totals are a lower bound.
2. **Snapshot data:** one day's cumulative figures. Without filing and decision dates we cannot measure time-to-decision directly. The age buckets apply only to applications that have not been viewed.
3. **Award vs principal:** "amount settled" may include s.16 interest (some states show over 100% recovery, e.g. Chhattisgarh at 111%), so recovery of principal is uncertain. Awards are not the same as money actually received, because enforcement after an award is not reported.
4. **Missing reasons:** rejection reasons and the industries of suppliers or buyers are not published. "Other" (49% of claims) is a mixed bucket that includes private companies.
5. **No ODR data:** filings after 15 Oct 2025 are not visible here.
6. **Clustering:** k = 3 is a choice made for interpretability on 21 states. The groups describe patterns and do not rank the councils.
7. **No synthetic data** is used anywhere. The interest calculator on the website is a formula applied to amounts the user enters, not data.

## 7. Recommendations

| # | Recommendation | For | Evidence | Measure of success |
|---|---|---|---|---|
| R1 | **Put the 45-day clock on the invoice.** Use the GST e-invoice acceptance date to flag MSE invoices unpaid after 45 days, and alert both parties automatically | Ministry of MSME, GSTN | 32,962 applications were never viewed; suppliers carry the whole burden of filing | Share of MSE invoices paid within 45 days |
| R2 | **Publish a buyer payment-days score** for listed companies and CPSEs, built from MSME Form-1 and TReDS data | MCA, SEBI, DPE | Government buyers: ₹57.7 lakh average claim, 49% recovery | Median days-to-pay among the top 500 buyers |
| R3 | **Service levels for state councils**: publish median days-to-decision and clear the 1 yr+ backlog first in the 7 backlogged states | State MSEFCs, Ministry of MSME | 76% of claimed money pending in that group; Karnataka shows it can be done | Never-viewed applications → 0 |
| R4 | **Pay from escrow for government and PSU dues:** an award against a ministry or PSU is paid from a central escrow and recovered from that department's budget | Ministry of Finance, DPE | Central Ministries return 30% of claims | Recovery rate for government buyers ≥ 80% |
| R5 | **Make TReDS use count, not registration:** report invoices accepted on TReDS per buyer | RBI, TReDS platforms | 68% of CPSEs registered by 2019, but delays persist | Share of eligible invoices discounted |
| R6 | **Guide suppliers at filing:** a pre-check in the ODR portal (Udyam status, proof of acceptance, s.15 dates) to reduce the 32% rejection rate | Ministry of MSME | 82,500 rejected applications | Rejection rate < 15% |
| R7 | **Product opportunity** (for the Fix My Itch founder audience): a receivables co-pilot for MSEs that tracks the 45-day clock, sends s.16 interest notices and offers TReDS discounting in one click | Fintechs | ₹20,029 crore pending; ₹4,096 crore/yr in uncollected interest | Days sales outstanding (DSO) of MSE users |

## 8. Sources

1. Razorpay, *Fix My Itch*, B2B Services: "Why can't SMEs negotiate favorable payment terms with large buyers?" (Itch 82.8). https://razorpay.com/m/fix-my-itch/
2. Ministry of MSME, *MSME Samadhaan: Delayed Payment Monitoring System*, public reports (accessed 9 Dec 2026). https://samadhaan.msme.gov.in/MyMsme/MSEFC/MSEFC_Welcome.aspx
3. Lok Sabha Unstarred Question No. 3028, *Pendency on MSME Samadhaan Portal*, answered 6 Aug 2026. https://sansad.in/getFile/lsapps/loksabhaquestions/annex/188/AU3028_5me0s9.pdf
4. The Micro, Small and Medium Enterprises Development Act, 2006, ss.15–24. https://www.indiacode.nic.in/handle/123456789/2013
5. Ministry of MSME, S.O. 4845(E), 7 Nov 2024 (TReDS onboarding, turnover > ₹250 crore). https://gazettetracker.com/g/CG-DL-E-07112024-258523
6. CBDT Circular No. 1/2024, explaining the Finance Act 2023 (s.43B(h)). https://www.incometaxindia.gov.in/w/circular-no.-1/2024-circular-explaining-the-provisions-of-the-finance-act-2023
7. PIB, MSME Day 2025 and launch of the ODR portal, 26 Jun 2025. https://www.pib.gov.in/PressReleseDetailm.aspx?PRID=2139800
8. RBI, Monetary Policy Statement, 4 Dec 2026 (Bank Rate 6.25%). https://www.rbi.org.in/SCRIPTs/BS_PressReleaseDisplay.aspx?prid=64116
9. LegalUp, *The MSME ODR portal: filing a delayed-payment reference* (filing only on ODR since 15 Oct 2025), Nov 2026. https://legalup.in/insights/msme-odr-portal-delayed-payment-reference

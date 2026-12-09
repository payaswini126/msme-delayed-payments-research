"""Analyse delayed payments to Indian micro & small enterprises (MSME Samadhaan snapshot).

Reads data/clean/*.csv (made by parse_samadhaan.py) and writes:
  outputs/findings.json         every number quoted in the report
  outputs/state_metrics.csv     per-state ratios + cluster label
  report/charts/*.png           static charts used in README / report
  site/data/report-data.json    data for the static showcase (no build step)
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
CLEAN, OUT, CH = ROOT / "data/clean", ROOT / "outputs", ROOT / "report/charts"
SITE = ROOT / "site/data"
for p in (OUT, CH, SITE):
    p.mkdir(parents=True, exist_ok=True)

INK, BG = "#15131F", "#F6F5F1"
PAL = {"lilac": "#A99BF0", "lime": "#DFFF3A", "coral": "#F26B5B", "yellow": "#F9D65C", "mint": "#BDEFD5",
       "sky": "#6FA8F5", "pink": "#F7A8D8", "teal": "#2F8F83"}
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.facecolor": BG, "figure.facecolor": BG, "axes.edgecolor": INK,
                     "axes.spines.top": False, "axes.spines.right": False, "font.size": 11})

# Statutory interest under MSMED Act s.16: 3x RBI Bank Rate, compounded monthly.
BANK_RATE = 6.25          # % RBI Bank Rate after the 4 Dec 2026 MPC decision
LS_PENDING_N, LS_PENDING_CR = 90756, 21030   # Lok Sabha USQ 3028, figures as on 30-07-2026


def r(x: float, d: int = 1) -> float | None:
    """Round for publishing; NaN (e.g. no decided cases) becomes null in JSON."""
    return None if pd.isna(x) else float(round(float(x), d))


def main() -> None:
    st = pd.read_csv(CLEAN / "state_summary.csv")
    bc = pd.read_csv(CLEAN / "buyer_category.csv")
    mg = pd.read_csv(CLEAN / "cpse_by_ministry.csv")
    tr = pd.read_csv(CLEAN / "cpse_treds.csv", parse_dates=["onboarded"])
    head = json.loads((CLEAN / "headline.json").read_text())

    tot = st[st.is_total].iloc[0]
    states = st[~st.is_total].copy()
    b_tot = bc[bc.buyer_category == "Grand Total"].iloc[0]

    # ---------- 1. National funnel ----------
    filed_n, filed_cr = int(b_tot.filed_n), float(b_tot.filed_cr)
    funnel = [
        {"stage": "Rejected by council", "n": int(b_tot.rejected_n), "cr": r(b_tot.rejected_cr)},
        {"stage": "Settled between parties", "n": int(b_tot.mutual_n), "cr": r(b_tot.mutual_cr)},
        {"stage": "Decided by council", "n": int(b_tot.disposed_n), "cr": r(b_tot.disposed_claim_cr)},
        {"stage": "Still in hearing", "n": int(b_tot.hearing_n), "cr": r(b_tot.hearing_cr)},
        {"stage": "Never viewed (1 yr+)", "n": int(b_tot.ready_n), "cr": r(b_tot.ready_cr)},
    ]
    for f in funnel:
        f["share_n"] = r(100 * f["n"] / filed_n)
        f["share_cr"] = r(100 * f["cr"] / filed_cr)
    recovery = float(b_tot.disposed_settled_cr / b_tot.disposed_claim_cr)
    pend_n, pend_cr = int(tot.total_pending_n), float(tot.total_pending_cr)
    eff_annual = (1 + 3 * BANK_RATE / 100 / 12) ** 12 - 1
    national = {
        "applications_filed": filed_n, "amount_claimed_cr": r(filed_cr, 0),
        "avg_claim_lakh": r(filed_cr * 100 / filed_n),
        "pending_n": pend_n, "pending_cr": r(pend_cr, 0),
        "pending_share_of_claims_pct": r(100 * pend_cr / filed_cr),
        "never_viewed_n": int(tot.pending_app_n), "never_viewed_cr": r(tot.pending_app_cr, 0),
        "never_viewed_all_over_1y": bool(tot.age_over_1y_n == tot.pending_app_n),
        "hearing_n": int(tot.hearing_n), "hearing_cr": r(tot.hearing_cr, 0),
        "disposed_n": int(b_tot.disposed_n), "disposed_claim_cr": r(b_tot.disposed_claim_cr, 0),
        "disposed_settled_cr": r(b_tot.disposed_settled_cr, 0),
        "recovery_paise_per_rupee": r(100 * recovery, 0),
        "rejected_pct": r(100 * b_tot.rejected_n / filed_n),
        "msefc_cases_total": int(head["msefc_cases_total"]), "msefc_cases_disposed": int(head["msefc_cases_disposed"]),
        "lok_sabha_jul2026_pending_n": LS_PENDING_N, "lok_sabha_jul2026_pending_cr": LS_PENDING_CR,
        "pending_change_since_jul_pct_n": r(100 * (pend_n - LS_PENDING_N) / LS_PENDING_N),
        "pending_change_since_jul_pct_cr": r(100 * (pend_cr - LS_PENDING_CR) / LS_PENDING_CR),
        "bank_rate_pct": BANK_RATE, "statutory_rate_pct": 3 * BANK_RATE,
        "statutory_effective_annual_pct": r(100 * eff_annual, 2),
        "statutory_interest_on_pending_cr_per_year": r(pend_cr * eff_annual, 0),
    }

    # ---------- 2. Buyer categories ----------
    cats = bc[bc.buyer_category != "Grand Total"].copy()
    cats["avg_claim_lakh"] = cats.filed_cr * 100 / cats.filed_n
    cats["rejected_pct"] = 100 * cats.rejected_n / cats.filed_n
    cats["recovery_pct"] = 100 * cats.disposed_settled_cr / cats.disposed_claim_cr
    cats["pending_cr"] = cats.ready_cr + cats.hearing_cr
    cats["pending_share_pct"] = 100 * cats.pending_cr / cats.filed_cr
    grp = cats.groupby("buyer_type").agg(filed_n=("filed_n", "sum"), filed_cr=("filed_cr", "sum"),
                                          rejected_n=("rejected_n", "sum"), settled=("disposed_settled_cr", "sum"),
                                          claim=("disposed_claim_cr", "sum"), pending_cr=("pending_cr", "sum"))
    grp["avg_claim_lakh"] = grp.filed_cr * 100 / grp.filed_n
    grp["recovery_pct"] = 100 * grp.settled / grp.claim
    grp["rejected_pct"] = 100 * grp.rejected_n / grp.filed_n
    grp["share_of_claims_pct"] = 100 * grp.filed_cr / grp.filed_cr.sum()
    buyer_types = {k: {c: r(v) for c, v in row.items()} for k, row in grp.iterrows()}
    cat_rows = [{"category": c.buyer_category, "type": c.buyer_type, "filed_n": int(c.filed_n), "filed_cr": r(c.filed_cr),
                 "avg_claim_lakh": r(c.avg_claim_lakh), "rejected_pct": r(c.rejected_pct),
                 "recovery_pct": None if pd.isna(c.recovery_pct) else r(c.recovery_pct), "pending_cr": r(c.pending_cr), "pending_share_pct": r(c.pending_share_pct)}
                for c in cats.sort_values("filed_cr", ascending=False).itertuples()]

    # ---------- 3. States ----------
    s = states[states.filed_n > 0].copy()
    s["pending_share_pct"] = 100 * s.total_pending_cr / s.filed_cr
    s["never_viewed_pct"] = 100 * s.pending_app_n / s.filed_n
    s["recovery_pct"] = np.where(s.disposed_claim_cr > 0, 100 * s.disposed_settled_cr / s.disposed_claim_cr.replace(0, np.nan), np.nan)
    s["decided_pct"] = 100 * s.disposed_n / s.filed_n
    s["avg_claim_lakh"] = s.filed_cr * 100 / s.filed_n
    s["share_of_national_pending_pct"] = 100 * s.total_pending_cr / pend_cr
    big = s[s.filed_n >= 1000].copy()          # stable ratios only
    feats = ["pending_share_pct", "never_viewed_pct", "recovery_pct", "decided_pct"]
    X = StandardScaler().fit_transform(big[feats].fillna(big[feats].median()))
    km = KMeans(n_clusters=3, n_init=50, random_state=7).fit(X)
    big["cluster"] = km.labels_
    prof = big.groupby("cluster")[feats].mean()
    # name clusters by behaviour: highest pending share = "Backlogged", highest decided = "Deciding", else "Settling early"
    order = {}
    order[prof.pending_share_pct.idxmax()] = "Backlogged"
    rest = [c for c in prof.index if c not in order]
    dec = max(rest, key=lambda c: prof.loc[c, "decided_pct"])
    order[dec] = "Steady deciders"
    for c in rest:
        order.setdefault(c, "High recovery")
    big["cluster_name"] = big.cluster.map(order)
    s = s.merge(big[["state", "cluster_name"]], on="state", how="left")
    s["cluster_name"] = s.cluster_name.fillna("Small volume (<1,000 filed)")
    s.to_csv(OUT / "state_metrics.csv", index=False)
    cluster_profile = {order[c]: {k: r(v) for k, v in row.items()} | {"states": int((big.cluster == c).sum())}
                       for c, row in prof.iterrows()}
    corr = float(big[["filed_n", "pending_share_pct"]].corr(method="spearman").iloc[0, 1])
    top5 = s.nlargest(5, "total_pending_cr")
    state_rows = [{"state": x.state.title().replace(" And ", " & "), "filed_n": int(x.filed_n), "filed_cr": r(x.filed_cr),
                   "pending_n": int(x.total_pending_n), "pending_cr": r(x.total_pending_cr),
                   "pending_share_pct": r(x.pending_share_pct), "never_viewed_n": int(x.pending_app_n),
                   "recovery_pct": None if pd.isna(x.recovery_pct) else r(x.recovery_pct),
                   "decided_pct": r(x.decided_pct), "avg_claim_lakh": r(x.avg_claim_lakh), "cluster": x.cluster_name}
                  for x in s.sort_values("total_pending_cr", ascending=False).itertuples()]
    ka = s[s.state == "KARNATAKA"].iloc[0]

    # ---------- 4. Central PSU dues by ministry ----------
    m = mg[mg.ministry != "Grand Total"].copy()
    m["pending_cr"] = m.ready_cr + m.hearing_cr
    m["recovery_pct"] = 100 * m.disposed_settled_cr / m.disposed_claim_cr.replace(0, np.nan)
    m_tot = mg[mg.ministry == "Grand Total"].iloc[0]
    top_m = m.nlargest(8, "filed_cr")
    ministries = [{"ministry": x.ministry.replace("Ministry of ", ""), "filed_n": int(x.filed_n), "filed_cr": r(x.filed_cr),
                   "pending_cr": r(x.pending_cr), "recovery_pct": None if pd.isna(x.recovery_pct) else r(x.recovery_pct),
                   "share_pct": r(100 * x.filed_cr / m_tot.filed_cr)} for x in top_m.itertuples()]
    top2_share = r(100 * top_m.head(2).filed_cr.sum() / m_tot.filed_cr)

    # ---------- 5. TReDS onboarding of CPSEs ----------
    first = tr.dropna(subset=["onboarded"]).groupby("cpse").onboarded.min()
    by_year = first.dt.year.value_counts().sort_index()
    plat = tr.platform.value_counts()
    multi = int((tr.groupby("cpse").platform.nunique() > 1).sum())
    treds = {"cpses": int(tr.cpse.nunique()), "registrations": int(len(tr)), "multi_platform_cpses": multi,
             "by_year": {int(k): int(v) for k, v in by_year.items()},
             "platforms": {k: int(v) for k, v in plat.items()},
             "onboarded_by_2019_pct": r(100 * (first.dt.year <= 2019).mean()),
             "onboarded_2025_or_later": int((first.dt.year >= 2025).sum())}

    findings = {"snapshot": "MSME Samadhaan public reports, fetched 2026-12-09 (IST)", "national": national,
                "funnel": funnel, "buyer_types": buyer_types, "categories": cat_rows, "states": state_rows,
                "top5_states_pending_share_pct": r(top5.total_pending_cr.sum() * 100 / pend_cr),
                "top5_states": [x.title() for x in top5.state],
                "cluster_profile": cluster_profile, "spearman_volume_vs_pending_share": r(corr, 2),
                "karnataka": {"filed_n": int(ka.filed_n), "filed_cr": r(ka.filed_cr), "pending_n": int(ka.total_pending_n),
                              "pending_cr": r(ka.total_pending_cr), "pending_share_pct": r(ka.pending_share_pct),
                              "recovery_pct": r(ka.recovery_pct), "cluster": ka.cluster_name},
                "cpse_ministries": ministries, "cpse_total_filed_cr": r(m_tot.filed_cr), "cpse_top2_ministry_share_pct": top2_share,
                "treds": treds}
    (OUT / "findings.json").write_text(json.dumps(findings, indent=2, allow_nan=False))
    (SITE / "report-data.json").write_text(json.dumps(findings, separators=(",", ":"), allow_nan=False))
    charts(findings, s)
    n = national
    print(f"filed {n['applications_filed']:,} | claimed Rs {n['amount_claimed_cr']:,} cr | pending {n['pending_n']:,} / Rs {n['pending_cr']:,} cr"
          f" | recovery {n['recovery_paise_per_rupee']} paise/Re | never viewed {n['never_viewed_n']:,}")
    print("clusters:", {k: v['states'] for k, v in cluster_profile.items()}, "spearman", r(corr, 2))
    print("buyer types:", {k: (v['avg_claim_lakh'], v['recovery_pct'], v['rejected_pct']) for k, v in buyer_types.items()})


def charts(f: dict, s: pd.DataFrame) -> None:
    # Funnel
    fig, ax = plt.subplots(figsize=(9, 4.4))
    cols = [PAL["coral"], PAL["mint"], PAL["lilac"], PAL["yellow"], PAL["pink"]]
    labels = [x["stage"] for x in f["funnel"]][::-1]
    vals = [x["cr"] for x in f["funnel"]][::-1]
    ax.barh(labels, vals, color=cols[::-1], edgecolor=INK, linewidth=1.5, height=0.62)
    for i, v in enumerate(vals):
        ax.text(v + 200, i, f"Rs {v:,.0f} cr", va="center", fontweight="bold")
    ax.set_xlabel("Amount claimed by micro & small suppliers (Rs crore)")
    ax.set_title("Where Rs 55,244 crore of delayed-payment claims ended up", loc="left", fontweight="bold")
    ax.set_xlim(0, max(vals) * 1.25)
    fig.tight_layout(); fig.savefig(CH / "01_claims_funnel.png", dpi=150); plt.close(fig)

    # States pending
    top = s.nlargest(12, "total_pending_cr").iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 5.2))
    cmap = {"Backlogged": PAL["coral"], "Steady deciders": PAL["teal"], "High recovery": PAL["sky"], "Small volume (<1,000 filed)": PAL["yellow"]}
    ax.barh(top.state.str.title(), top.total_pending_cr, color=[cmap[c] for c in top.cluster_name], edgecolor=INK, linewidth=1.2)
    for i, (v, p) in enumerate(zip(top.total_pending_cr, top.pending_share_pct)):
        ax.text(v + 40, i, f"Rs {v:,.0f} cr  ({p:.0f}% of claims)", va="center", fontsize=9)
    ax.set_xlim(0, top.total_pending_cr.max() * 1.45)
    ax.set_title("Pending delayed-payment dues by state (colour = KMeans cluster)", loc="left", fontweight="bold")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=v, label=k) for k, v in cmap.items() if k in set(top.cluster_name)], frameon=False, loc="lower right")
    fig.tight_layout(); fig.savefig(CH / "02_states_pending.png", dpi=150); plt.close(fig)

    # Buyer categories
    c = pd.DataFrame(f["categories"]).sort_values("recovery_pct")
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(c.category, c.recovery_pct, color=[PAL["lilac"] if t.startswith("Gov") else PAL["lime"] for t in c.type], edgecolor=INK)
    c = c.dropna(subset=["recovery_pct"])
    ax.cla(); ax.barh(c.category, c.recovery_pct, color=[PAL["lilac"] if t.startswith("Gov") else PAL["lime"] for t in c.type], edgecolor=INK)
    for i, (v, a) in enumerate(zip(c.recovery_pct, c.avg_claim_lakh)):
        ax.text(v + 1, i, f"{v:.0f}%  · avg claim Rs {a:.1f} L", va="center", fontsize=9)
    ax.set_xlim(0, 100); ax.set_xlabel("Amount awarded as % of amount claimed, in cases the council decided")
    ax.set_title("Recovery by buyer type (lilac = government / PSU, lime = private)", loc="left", fontweight="bold")
    fig.tight_layout(); fig.savefig(CH / "03_recovery_by_buyer.png", dpi=150); plt.close(fig)

    # TReDS
    by = f["treds"]["by_year"]
    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.bar([str(k) for k in by], list(by.values()), color=PAL["sky"], edgecolor=INK, linewidth=1.3)
    ax.set_title("Central PSUs: year of first TReDS onboarding", loc="left", fontweight="bold")
    ax.set_ylabel("CPSEs")
    fig.tight_layout(); fig.savefig(CH / "04_treds_onboarding.png", dpi=150); plt.close(fig)


if __name__ == "__main__":
    main()

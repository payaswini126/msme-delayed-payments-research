"""Parse the saved Samadhaan HTML report pages into tidy CSV files in data/clean/.

Samadhaan renders each cell as "<count>  <amount>" (and disposed cells as
"<count>  <claimed>  <settled>"), so every cell is split into numeric parts.
Amounts are in Rs crore, exactly as published.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "html"
CLEAN = ROOT / "data" / "clean"


def nums(cell) -> list[float]:
    return [float(x.replace(",", "")) for x in re.findall(r"-?[\d,]*\.?\d+", str(cell))]


def split_table(page: str, spec: list[tuple[str, list[str]]]) -> pd.DataFrame:
    """spec = [(column_prefix, [names of the numbers inside that cell]), ...] after S.No. + name."""
    t = pd.read_html(RAW / f"{page}.html", flavor="lxml")[0]
    rows = []
    for _, r in t.iterrows():
        vals = r.tolist()
        rec = {"name": str(vals[1]).strip()}
        for (prefix, parts), cell in zip(spec, vals[2:]):
            got = nums(cell)
            if len(got) != len(parts):
                raise ValueError(f"{page}: {rec['name']} {prefix} expected {parts}, got {cell!r}")
            for p, v in zip(parts, got):
                rec[f"{prefix}_{p}"] = v
        rows.append(rec)
    return pd.DataFrame(rows)


def to_int(df: pd.DataFrame) -> pd.DataFrame:
    for c in df.columns:
        if c.endswith("_n"):
            df[c] = df[c].astype(int)
    return df


def main() -> None:
    CLEAN.mkdir(parents=True, exist_ok=True)
    NC = ["n", "cr"]

    # 1. State pendency (filed, pending applications, cases under hearing)
    sp = split_table("MSEFC_StatePendingRpt", [("filed", NC), ("pending_app", NC), ("hearing", NC), ("total_pending", NC)])
    # 2. State ageing / disposal report
    sa = split_table("MSEFC_StateWise_AgeRpt", [("filed", NC), ("disposed", ["n", "claim_cr", "settled_cr"]),
                                                ("action_taken", NC), ("pending_now", NC), ("age_0_15", NC),
                                                ("age_16_30", NC), ("age_31_60", NC), ("age_61_90", NC),
                                                ("age_91_180", NC), ("age_181_365", NC), ("age_over_1y", NC)])
    state = sp.merge(sa.drop(columns=["filed_n", "filed_cr"]), on="name", how="left")
    state = to_int(state.rename(columns={"name": "state"}))
    state["is_total"] = state["state"].eq("Grand Total")
    state.to_csv(CLEAN / "state_summary.csv", index=False)

    # 3. Outcome by buyer category (all 13 respondent categories)
    bc = split_table("MSEFC_ReportAllAmount", [("filed", NC), ("rejected", NC), ("mutual", NC), ("ready", NC),
                                               ("actionable", NC), ("disposed", ["n", "claim_cr", "settled_cr"]),
                                               ("hearing", NC)])
    bc = to_int(bc.rename(columns={"name": "buyer_category"}))
    gov = {"Central Ministries", "Central Department", "Central PSU", "Railway Zone", "Railway Division",
           "Ordnance Factory", "Statutory Bodies", "State Govt.", "State PSU"}
    bc["buyer_type"] = bc["buyer_category"].map(lambda c: "Total" if c == "Grand Total" else ("Government / PSU" if c in gov else "Private / other"))
    bc.to_csv(CLEAN / "buyer_category.csv", index=False)

    # 4. Central PSU dues grouped by administrative ministry
    mg = split_table("MSEFC_PublicGroupAmtRpt", [("filed", NC), ("rejected", NC), ("mutual", NC), ("ready", NC),
                                                 ("actionable", NC), ("disposed", ["n", "claim_cr", "settled_cr"]),
                                                 ("hearing", NC)])
    to_int(mg.rename(columns={"name": "ministry"})).to_csv(CLEAN / "cpse_by_ministry.csv", index=False)

    # 5. CPSEs on TReDS (one row per CPSE x platform)
    tr = pd.read_html(RAW / "MSEFC_CPSETReDs_Status.html", flavor="lxml")[0]
    tr.columns = ["sno", "cpse", "ministry", "platform", "onboarded"]
    tr["onboarded"] = pd.to_datetime(tr["onboarded"], format="%d/%b/%Y", errors="coerce")
    tr["platform"] = tr["platform"].str.strip()
    tr.drop(columns="sno").to_csv(CLEAN / "cpse_treds.csv", index=False)

    # 6. Headline counters from the welcome page
    html = (RAW / "MSEFC_Welcome.html").read_text(encoding="utf-8", errors="ignore")
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", "", html, flags=re.S)))
    def grab(label: str) -> float:
        m = re.search(r"([\d,]+(?:\.\d+)?)\s+" + re.escape(label), text)
        if not m:
            raise ValueError(label)
        return float(m.group(1).replace(",", ""))
    head = {
        "applications_filed": grab("Applications filed by MSEs"),
        "mutually_settled": grab("Applications Mutually Settled"),
        "yet_to_be_viewed": grab("Applications yet to be viewed by MSEFC Council"),
        "rejected": grab("Applications Rejected by MSEFC Council"),
        "cases_disposed": grab("Cases Disposed by MSEFC Council"),
        "cases_under_consideration": grab("Cases Currently under Consideration by MSEFC"),
    }
    m = re.search(r"Total Cases filed in MSE Facilitation Council \(MSEFC\) ([\d,]+) Cases Filed .*? ([\d.]+) Amount Payable .*? ([\d,]+) Cases Disposed .*? ([\d.]+) Amount Involved", text)
    head.update({"msefc_cases_total": float(m.group(1)), "msefc_cases_amount_cr": float(m.group(2)),
                 "msefc_cases_disposed": float(m.group(3)), "msefc_disposed_amount_cr": float(m.group(4))})
    (CLEAN / "headline.json").write_text(json.dumps(head, indent=2))
    print(f"states={len(state)-1} buyer_categories={len(bc)-1} ministries={len(mg)-1} cpse_treds_rows={len(tr)}")


if __name__ == "__main__":
    main()

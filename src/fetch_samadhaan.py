"""Download the public MSME Samadhaan (Delayed Payment Monitoring System) report pages.

All pages are public, need no login and are published by the Ministry of MSME,
Government of India: https://samadhaan.msme.gov.in/MyMsme/MSEFC/MSEFC_Welcome.aspx

Usage:  python src/fetch_samadhaan.py          # refresh the snapshot in data/raw/html
The committed snapshot was taken on 2026-12-09 (IST); see data/raw/manifest.json.
"""
from __future__ import annotations

import hashlib
import json
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path

import requests

BASE = "https://samadhaan.msme.gov.in/MyMsme/MSEFC/"
PAGES = {
    "MSEFC_Welcome": "Headline counters (applications, cases, amounts)",
    "MSEFC_StatePendingRpt": "State-wise filed vs pending applications and cases",
    "MSEFC_StateWise_AgeRpt": "State-wise disposal, settlement and pendency age",
    "MSEFC_ReportAllAmount": "Outcome by buyer (respondent) category",
    "MSEFC_CategoryAmtAge_Rpt": "Government buyer categories: disposal and settlement",
    "MSEFC_PublicGroupAmtRpt": "Central PSU dues grouped by administrative ministry",
    "MSEFC_GovtMutlRpt": "Mutual settlements by government agencies",
    "MSEFC_CPSETReDs_Status": "CPSEs onboarded on TReDS platforms (with dates)",
}
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "html"
IST = timezone(timedelta(hours=5, minutes=30))


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    manifest = []
    for name, desc in PAGES.items():
        url = f"{BASE}{name}.aspx"
        for attempt in range(3):
            try:
                r = requests.get(url, timeout=90, headers={"User-Agent": "Mozilla/5.0 (research; msme-delayed-payments-research)"})
                r.raise_for_status()
                break
            except requests.RequestException as exc:  # government site can be slow
                print(f"retry {attempt + 1} {name}: {exc}")
                time.sleep(5)
        else:
            raise SystemExit(f"could not download {url}")
        (RAW / f"{name}.html").write_bytes(r.content)
        manifest.append({"page": name, "description": desc, "url": url, "bytes": len(r.content),
                         "sha256": hashlib.sha256(r.content).hexdigest(),
                         "fetched_at": datetime.now(IST).isoformat(timespec="seconds")})
        print(f"ok {name} {len(r.content):,} bytes")
    (ROOT / "data" / "raw" / "manifest.json").write_text(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()

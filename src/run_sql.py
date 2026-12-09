"""Run sql/queries.sql against the clean CSVs with DuckDB (same SQL runs on MySQL 8 after schema_mysql.sql).

Writes outputs/sql_results.md and optionally a SQLite copy (data/clean/samadhaan.sqlite) for BI tools.
"""
from __future__ import annotations

import re
import sqlite3
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data/clean"
TABLES = ["state_summary", "buyer_category", "cpse_by_ministry", "cpse_treds"]


def main() -> None:
    con = duckdb.connect()
    for t in TABLES:
        con.execute(f"CREATE TABLE {t} AS SELECT * FROM read_csv_auto('{(CLEAN / (t + '.csv')).as_posix()}', header=true)")
    sql = (ROOT / "sql/queries.sql").read_text()
    blocks = re.split(r"^-- name: ", sql, flags=re.M)[1:]
    out = ["# SQL results (DuckDB on the 2026-12-09 Samadhaan snapshot)\n"]
    for b in blocks:
        name, body = b.split("\n", 1)
        df = con.execute(body.strip().rstrip(";")).df()
        out.append(f"## {name.strip()}\n\n```sql\n{body.strip()}\n```\n\n{df.to_markdown(index=False)}\n")
        print(f"{name.strip()}: {len(df)} rows")
    (ROOT / "outputs/sql_results.md").write_text("\n".join(out))
    with sqlite3.connect(CLEAN / "samadhaan.sqlite") as lite:
        for t in TABLES:
            pd.read_csv(CLEAN / f"{t}.csv").to_sql(t, lite, if_exists="replace", index=False)


if __name__ == "__main__":
    main()

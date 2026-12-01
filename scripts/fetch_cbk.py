"""Refresh data/cbk_mobile_payments.csv from the Central Bank of Kenya website.

    python scripts/fetch_cbk.py

Source page: https://www.centralbank.go.ke/national-payments-system/mobile-payments/
The page holds one table: Year, Month, Active Agents, Total Registered Mobile Money
Accounts (Millions), Total Agent Cash in Cash Out (Volume Million),
Total Agent Cash in Cash Out (Value KSh billions).
"""
from __future__ import annotations

import io
import sys
from pathlib import Path

import pandas as pd

URL = "https://www.centralbank.go.ke/national-payments-system/mobile-payments/"
DEST = Path(__file__).resolve().parents[1] / "data" / "cbk_mobile_payments.csv"
COLS = ["active_agents", "registered_accounts_mn", "agent_cico_volume_mn", "agent_cico_value_ksh_bn"]


def parse(html: str) -> pd.DataFrame:
    """Turn the CBK page HTML into the tidy monthly CSV format used by this project."""
    table = pd.read_html(io.StringIO(html), thousands=",")[0]
    rows = table.astype(str)
    # The header row may be the first data row (the page has a blank row above it)
    header_pos = rows.apply(lambda r: r.str.strip().str.lower().eq("year").any(), axis=1)
    if header_pos.any():
        rows = rows.loc[header_pos.idxmax() + 1:]
    rows = rows.iloc[:, :6]
    rows.columns = ["year", "month"] + COLS
    rows = rows[rows["year"].str.fullmatch(r"\d{4}")]
    out = pd.DataFrame({
        "date": pd.to_datetime(rows["year"] + "-" + rows["month"].str.strip() + "-01", format="%Y-%B-%d"),
    })
    for c in COLS:
        out[c] = pd.to_numeric(rows[c].str.replace(",", ""), errors="raise")
    out["active_agents"] = out["active_agents"].astype(int)
    return out.drop_duplicates("date").sort_values("date").reset_index(drop=True)


def main():
    import requests  # imported here so parse() can be tested without network access
    html = requests.get(URL, timeout=60, headers={"User-Agent": "Mozilla/5.0"}).text
    df = parse(html)
    full = pd.date_range(df["date"].min(), df["date"].max(), freq="MS")
    missing = sorted(set(full) - set(df["date"]))
    if missing:
        sys.exit(f"Missing months in CBK table: {missing[:5]}...")
    df.to_csv(DEST, index=False, date_format="%Y-%m-%d")
    print(f"Saved {len(df)} months ({df['date'].min():%b %Y} - {df['date'].max():%b %Y}) to {DEST}")


if __name__ == "__main__":
    main()
